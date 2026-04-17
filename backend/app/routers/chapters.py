from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from textblob import TextBlob

from app.database import get_db
from app.deps import get_current_user
from app.models import ChapterTutorSession, User
from app.schemas import ChapterTextOut, ChapterTutorReplyIn, ChapterTutorReplyOut, ChapterTutorStartOut, ChapterSummary
from app.services.books_loader import book_by_id
from app.services.chapter_corpus import corpus_slug_for_book, load_chapter_meta, load_chapter_text
from app.services.chapter_tutor import build_tutor_payload, evaluate_turn
from app.services import tutor_llm
from app.services.recommender import invalidate_recommender_cache

router = APIRouter(prefix="/books", tags=["chapter-reading"])


def _chapter_title(meta: list[dict], chapter_index: int) -> str:
    for m in meta:
        if int(m.get("index", -1)) == chapter_index:
            return str(m.get("title", f"Chapter {chapter_index + 1}"))
    return f"Chapter {chapter_index + 1}"


def _require_chapter_book(book_id: str) -> tuple[dict, str]:
    b = book_by_id(book_id)
    if not b or b.get("content_mode") != "chapters":
        raise HTTPException(status_code=404, detail="Book not found or not a chapter edition")
    slug = corpus_slug_for_book(b)
    if not slug:
        raise HTTPException(status_code=404, detail="Corpus missing")
    return b, slug


@router.get("/{book_id}/chapters", response_model=list[ChapterSummary])
def list_chapters(book_id: str, user: User = Depends(get_current_user)):
    _, slug = _require_chapter_book(book_id)
    meta = load_chapter_meta(slug)
    return [ChapterSummary(index=int(m["index"]), title=m["title"], word_count=int(m["word_count"])) for m in meta]


@router.get("/{book_id}/chapters/{chapter_index}/text", response_model=ChapterTextOut)
def get_chapter_text(book_id: str, chapter_index: int, user: User = Depends(get_current_user)):
    _, slug = _require_chapter_book(book_id)
    text = load_chapter_text(slug, chapter_index)
    if not text.strip():
        raise HTTPException(status_code=404, detail="Chapter not found")
    meta = load_chapter_meta(slug)
    title = _chapter_title(meta, chapter_index)
    return ChapterTextOut(index=chapter_index, title=title, text=text)


@router.post("/{book_id}/chapters/{chapter_index}/tutor/start", response_model=ChapterTutorStartOut)
def start_tutor_session(
    book_id: str,
    chapter_index: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _, slug = _require_chapter_book(book_id)
    text = load_chapter_text(slug, chapter_index)
    if not text.strip():
        raise HTTPException(status_code=404, detail="Chapter not found")
    meta = load_chapter_meta(slug)
    title = _chapter_title(meta, chapter_index)
    payload = build_tutor_payload(slug, chapter_index, title, text)
    b = book_by_id(book_id)
    book_title = b.get("title", "") if b else ""
    opening = tutor_llm.polish_opening(book_title, title, payload["opening"], text)
    turns_public = list(payload["turns_public"])
    if turns_public:
        first_prompt = turns_public[0].get("prompt", "")
        if first_prompt:
            turns_public[0] = {
                "prompt": tutor_llm.rewrite_next_prompt(first_prompt, book_title, title),
            }
    sid = str(uuid.uuid4())
    row = ChapterTutorSession(
        id=sid,
        user_id=user.id,
        book_id=book_id,
        chapter_index=chapter_index,
        transcript=[],
        overall_score=0.0,
        sentiment_label="neutral",
        sentiment_polarity=0.0,
        summary="",
        is_complete=False,
    )
    db.add(row)
    db.commit()
    return ChapterTutorStartOut(
        session_id=sid,
        opening=opening,
        closing=payload["closing"],
        turns=turns_public,
        total_steps=payload["total_steps"],
    )


@router.post("/{book_id}/chapters/{chapter_index}/tutor/{session_id}/reply", response_model=ChapterTutorReplyOut)
def tutor_reply(
    book_id: str,
    chapter_index: int,
    session_id: str,
    body: ChapterTutorReplyIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _, slug = _require_chapter_book(book_id)
    row = db.query(ChapterTutorSession).filter(ChapterTutorSession.id == session_id).first()
    if not row or row.user_id != user.id:
        raise HTTPException(status_code=404, detail="Session not found")
    if row.book_id != book_id or row.chapter_index != chapter_index:
        raise HTTPException(status_code=400, detail="Session does not match this chapter")
    if row.is_complete:
        raise HTTPException(status_code=400, detail="Session already completed")

    text = load_chapter_text(slug, chapter_index)
    meta = load_chapter_meta(slug)
    title = _chapter_title(meta, chapter_index)
    payload = build_tutor_payload(slug, chapter_index, title, text)
    turns_full = payload["turns_full"]
    closing = payload["closing"]

    if body.step_index < 0 or body.step_index >= len(turns_full):
        raise HTTPException(status_code=400, detail="Invalid step index")

    turn = turns_full[body.step_index]
    accepted, sim = evaluate_turn(body.message, turn)
    b = book_by_id(book_id)
    book_title = b.get("title", "") if b else ""

    transcript: list = list(row.transcript or [])
    transcript.append({"role": "user", "text": body.message, "step": body.step_index})

    tutor_messages: list[dict] = []

    if not accepted:
        hint_text = tutor_llm.rewrite_hint(
            book_title,
            title,
            turn.get("prompt", ""),
            body.message,
            turn["hint"],
            text,
        )
        transcript.append({"role": "tutor", "text": hint_text, "kind": "hint", "step": body.step_index})
        tutor_messages.append({"role": "tutor", "text": hint_text})
        row.transcript = transcript
        db.add(row)
        db.commit()
        return ChapterTutorReplyOut(
            accepted=False,
            similarity=round(sim, 4),
            tutor_messages=tutor_messages,
            step_index=body.step_index,
            chapter_complete=False,
            next_prompt=None,
        )

    praise_text = tutor_llm.rewrite_praise(
        book_title,
        title,
        turn.get("prompt", ""),
        body.message,
        turn["praise"],
    )
    transcript.append(
        {
            "role": "tutor",
            "text": praise_text,
            "kind": "praise",
            "step": body.step_index,
            "similarity": round(sim, 4),
        }
    )
    tutor_messages.append({"role": "tutor", "text": praise_text})

    next_prompt: str | None = None
    chapter_complete = False
    if body.step_index + 1 < len(turns_full):
        raw_next = turns_full[body.step_index + 1]["prompt"]
        next_prompt = tutor_llm.rewrite_next_prompt(raw_next, book_title, title)
    else:
        chapter_complete = True
        closing_out = tutor_llm.rewrite_closing(book_title, title, closing)
        tutor_messages.append({"role": "tutor", "text": closing_out})
        transcript.append({"role": "tutor", "text": closing_out, "kind": "closing"})
        sims = [
            float(t["similarity"])
            for t in transcript
            if isinstance(t, dict) and t.get("kind") == "praise" and "similarity" in t
        ]
        row.overall_score = round(sum(sims) / len(sims) * 100, 1) if sims else 0.0
        utexts = [t["text"] for t in transcript if isinstance(t, dict) and t.get("role") == "user"]
        blob = TextBlob(" ".join(utexts))
        pol = float(blob.sentiment.polarity)
        row.sentiment_polarity = round(pol, 3)
        if pol > 0.1:
            row.sentiment_label = "positive"
        elif pol < -0.1:
            row.sentiment_label = "negative"
        else:
            row.sentiment_label = "neutral"
        row.summary = f"Finished tutor chat after Chapter {chapter_index + 1}."
        row.is_complete = True
        invalidate_recommender_cache()

    row.transcript = transcript
    db.add(row)
    db.commit()

    return ChapterTutorReplyOut(
        accepted=True,
        similarity=round(sim, 4),
        tutor_messages=tutor_messages,
        step_index=body.step_index,
        chapter_complete=chapter_complete,
        next_prompt=next_prompt,
    )

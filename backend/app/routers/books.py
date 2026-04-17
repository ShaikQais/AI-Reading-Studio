from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import BookFavorite, BookRating, ReaderReflection, ReadingEvent, User
from app.schemas import (
    BookDetailOut,
    BookFacetsOut,
    BookOut,
    BookReflectionSubmitIn,
    ChapterSummary,
    QuizQuestionPublic,
    RatingIn,
    ReadingEventIn,
    TasteQuestionOut,
    TasteSubmitOut,
)
from app.services.book_reflection_data import questions_for_book, valid_question_ids_for_book
from app.services.books_loader import all_books, book_by_id, catalog_facets, filter_books
from app.services.chapter_corpus import corpus_slug_for_book, load_chapter_meta
from app.services.recommender import invalidate_recommender_cache

router = APIRouter(prefix="/books", tags=["books"])


def _to_book_out(b: dict) -> BookOut:
    return BookOut(
        id=b["id"],
        title=b["title"],
        author=b["author"],
        genre=b["genre"],
        year=b.get("year"),
        description=b.get("description", ""),
        avg_rating_hint=float(b["avg_rating_hint"]) if b.get("avg_rating_hint") is not None else None,
        content_mode=b.get("content_mode", "legacy"),
        cover_image_url=b.get("cover_image_url"),
    )


@router.get("/favorites/list", response_model=list[BookOut])
def list_favorites(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ids = [f.book_id for f in db.query(BookFavorite).filter(BookFavorite.user_id == user.id).all()]
    books = [b for b in all_books() if b["id"] in set(ids)]
    return [_to_book_out(b) for b in books]


@router.get("/facets", response_model=BookFacetsOut)
def get_book_facets(_user: User = Depends(get_current_user)):
    f = catalog_facets()
    return BookFacetsOut(genres=f["genres"], content_modes=f["content_modes"])


@router.get("", response_model=list[BookOut])
def list_books(
    q: str | None = Query(default=None, description="Search title, author, genre, description"),
    genre: str | None = Query(default=None, description="Exact genre string from facets"),
    content_mode: str | None = Query(
        default=None, description="chapters | external | legacy"
    ),
    year_min: int | None = Query(default=None, ge=1000, le=2100),
    year_max: int | None = Query(default=None, ge=1000, le=2100),
    author: str | None = Query(default=None, description="Substring match on author name"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    books = all_books()
    if content_mode and content_mode not in ("chapters", "external", "legacy"):
        raise HTTPException(status_code=400, detail="content_mode must be chapters, external, or legacy")
    if year_min is not None and year_max is not None and year_min > year_max:
        raise HTTPException(status_code=400, detail="year_min cannot exceed year_max")

    books = filter_books(
        books,
        q=q,
        genre=genre,
        content_mode=content_mode,
        year_min=year_min,
        year_max=year_max,
        author=author,
    )
    if q and q.strip():
        ev = ReadingEvent(user_id=user.id, book_id="", event_type="search_hit", query=q.strip())
        db.add(ev)
        db.commit()
    return [_to_book_out(b) for b in books]


@router.get("/{book_id}", response_model=BookDetailOut)
def get_book(book_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = book_by_id(book_id)
    if not b:
        raise HTTPException(status_code=404, detail="Book not found")
    ev = ReadingEvent(user_id=user.id, book_id=book_id, event_type="view", query=None)
    db.add(ev)
    db.commit()
    out = _to_book_out(b)
    mode = b.get("content_mode", "legacy")
    if mode == "chapters":
        slug = corpus_slug_for_book(b)
        ch_meta: list[ChapterSummary] = []
        if slug:
            ch_meta = [
                ChapterSummary(index=int(m["index"]), title=m["title"], word_count=int(m["word_count"]))
                for m in load_chapter_meta(slug)
            ]
        detail = out.model_dump()
        detail.update(
            {
                "content_mode": "chapters",
                "chapters": ch_meta,
                "comprehension_passage": "",
                "questions": [],
                "reading_note": b.get("reading_note"),
                "external_read_url": None,
                "external_link_label": None,
            }
        )
        return BookDetailOut(**detail)
    if mode == "external":
        qs = [QuizQuestionPublic(question=x["question"]) for x in b.get("questions", [])]
        detail = out.model_dump()
        detail.update(
            {
                "content_mode": "external",
                "chapters": [],
                "comprehension_passage": b.get("comprehension_passage", ""),
                "questions": qs,
                "reading_note": b.get("reading_note"),
                "external_read_url": b.get("external_read_url"),
                "cover_image_url": b.get("cover_image_url"),
                "external_link_label": b.get("external_link_label"),
            }
        )
        return BookDetailOut(**detail)
    qs = [QuizQuestionPublic(question=x["question"]) for x in b.get("questions", [])]
    detail = out.model_dump()
    detail.update(
        {
            "content_mode": "legacy",
            "chapters": [],
            "comprehension_passage": b.get("comprehension_passage", ""),
            "questions": qs,
            "reading_note": b.get("reading_note"),
            "external_read_url": None,
            "external_link_label": None,
        }
    )
    return BookDetailOut(**detail)


@router.get("/{book_id}/reflection-questions", response_model=list[TasteQuestionOut])
def book_reflection_questions(book_id: str, _user: User = Depends(get_current_user)):
    if not book_by_id(book_id):
        raise HTTPException(status_code=404, detail="Book not found")
    out: list[TasteQuestionOut] = []
    for q in questions_for_book(book_id):
        qid = str(q.get("id", "")).strip()
        prompt = str(q.get("prompt", "")).strip()
        if not qid or not prompt:
            continue
        out.append(
            TasteQuestionOut(
                id=qid,
                prompt=prompt,
                placeholder=str(q.get("placeholder", "")).strip(),
            )
        )
    return out


@router.post("/{book_id}/reflection-responses", response_model=TasteSubmitOut)
def book_reflection_responses(
    book_id: str,
    body: BookReflectionSubmitIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not book_by_id(book_id):
        raise HTTPException(status_code=404, detail="Book not found")
    allowed = valid_question_ids_for_book(book_id)
    if not allowed:
        raise HTTPException(status_code=503, detail="Reflection questions not configured")
    normalized: list[dict] = []
    for a in body.answers:
        qid = a.question_id.strip()
        if qid not in allowed:
            raise HTTPException(status_code=400, detail=f"Unknown question_id: {qid}")
        text = a.text.strip()
        if len(text) < 2:
            raise HTTPException(status_code=400, detail=f"Answer too short for {qid}")
        normalized.append({"question_id": qid, "text": text})
    row = ReaderReflection(user_id=user.id, book_id=book_id, answers=normalized)
    db.add(row)
    db.commit()
    invalidate_recommender_cache()
    return TasteSubmitOut(ok=True, saved_answers=len(normalized))


@router.post("/{book_id}/rate")
def rate_book(
    book_id: str,
    payload: RatingIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not book_by_id(book_id):
        raise HTTPException(status_code=404, detail="Book not found")
    existing = (
        db.query(BookRating).filter(BookRating.user_id == user.id, BookRating.book_id == book_id).first()
    )
    if existing:
        existing.rating = payload.rating
        db.add(existing)
    else:
        db.add(BookRating(user_id=user.id, book_id=book_id, rating=payload.rating))
    db.commit()
    invalidate_recommender_cache()
    return {"ok": True}


@router.post("/{book_id}/favorite")
def favorite_book(book_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not book_by_id(book_id):
        raise HTTPException(status_code=404, detail="Book not found")
    exists = (
        db.query(BookFavorite).filter(BookFavorite.user_id == user.id, BookFavorite.book_id == book_id).first()
    )
    if exists:
        db.delete(exists)
        db.commit()
        return {"favorited": False}
    db.add(BookFavorite(user_id=user.id, book_id=book_id))
    db.commit()
    return {"favorited": True}


@router.post("/{book_id}/reading-event")
def reading_event(
    book_id: str,
    payload: ReadingEventIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.event_type == "view" and not book_by_id(book_id):
        raise HTTPException(status_code=404, detail="Book not found")
    db.add(
        ReadingEvent(
            user_id=user.id,
            book_id=book_id if payload.event_type == "view" else "",
            event_type=payload.event_type,
            query=payload.query,
        )
    )
    db.commit()
    return {"ok": True}

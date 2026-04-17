from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import ChapterTutorSession, ComprehensionAttempt, User
from app.schemas import ComprehensionResultOut, ComprehensionSubmit, ProgressItem
from app.services.books_loader import book_by_id
from app.services.comprehension import evaluate_answers
from app.services.recommender import invalidate_recommender_cache

router = APIRouter(tags=["comprehension"])


@router.post("/books/{book_id}/comprehension", response_model=ComprehensionResultOut)
def submit_comprehension(
    book_id: str,
    payload: ComprehensionSubmit,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    b = book_by_id(book_id)
    if not b:
        raise HTTPException(status_code=404, detail="Book not found")
    questions = b.get("questions", [])
    if len(payload.answers) != len(questions):
        raise HTTPException(
            status_code=400,
            detail=f"Expected {len(questions)} answers, got {len(payload.answers)}",
        )
    result = evaluate_answers(questions, payload.answers)
    row = ComprehensionAttempt(
        user_id=user.id,
        book_id=book_id,
        overall_score=result["overall_score"],
        per_question=result["per_question"],
        sentiment_label=result["sentiment_label"],
        sentiment_polarity=result["sentiment_polarity"],
        feedback_summary=result["feedback_summary"],
    )
    db.add(row)
    db.commit()
    invalidate_recommender_cache()
    public_per_q = [
        {k: v for k, v in item.items() if k != "reference_answer"} for item in result["per_question"]
    ]
    return ComprehensionResultOut(
        overall_score=result["overall_score"],
        per_question=public_per_q,
        sentiment_label=result["sentiment_label"],
        sentiment_polarity=result["sentiment_polarity"],
        feedback_summary=result["feedback_summary"],
    )


@router.get("/progress", response_model=list[ProgressItem])
def progress(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    quizzes = (
        db.query(ComprehensionAttempt)
        .filter(ComprehensionAttempt.user_id == user.id)
        .order_by(ComprehensionAttempt.created_at.desc())
        .all()
    )
    chats = (
        db.query(ChapterTutorSession)
        .filter(ChapterTutorSession.user_id == user.id, ChapterTutorSession.is_complete.is_(True))
        .order_by(ChapterTutorSession.created_at.desc())
        .all()
    )
    out: list[ProgressItem] = []
    for r in quizzes:
        b = book_by_id(r.book_id)
        title = b["title"] if b else r.book_id
        out.append(
            ProgressItem(
                kind="quiz",
                book_id=r.book_id,
                book_title=title,
                overall_score=r.overall_score,
                created_at=r.created_at,
                sentiment_label=r.sentiment_label,
                detail=r.feedback_summary[:200] if r.feedback_summary else None,
            )
        )
    for r in chats:
        b = book_by_id(r.book_id)
        title = b["title"] if b else r.book_id
        out.append(
            ProgressItem(
                kind="chapter_chat",
                book_id=r.book_id,
                book_title=title,
                overall_score=r.overall_score,
                created_at=r.created_at,
                sentiment_label=r.sentiment_label,
                chapter_index=r.chapter_index,
                detail=r.summary or None,
            )
        )
    out.sort(key=lambda x: x.created_at, reverse=True)
    return out

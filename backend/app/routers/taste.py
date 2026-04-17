from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import TasteResponse, User
from app.schemas import TasteQuestionOut, TasteSubmitIn, TasteSubmitOut
from app.services.recommender import invalidate_recommender_cache
from app.services.taste_data import load_taste_questions, valid_question_ids

router = APIRouter(prefix="/taste", tags=["taste"])


@router.get("/questions", response_model=list[TasteQuestionOut])
def taste_questions(user: User = Depends(get_current_user)):
    out: list[TasteQuestionOut] = []
    for q in load_taste_questions():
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


@router.post("/responses", response_model=TasteSubmitOut)
def submit_taste(
    body: TasteSubmitIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    allowed = valid_question_ids()
    if not allowed:
        raise HTTPException(status_code=503, detail="Taste questions not configured")

    normalized: list[dict] = []
    for a in body.answers:
        qid = a.question_id.strip()
        if qid not in allowed:
            raise HTTPException(status_code=400, detail=f"Unknown question_id: {qid}")
        text = a.text.strip()
        if len(text) < 2:
            raise HTTPException(status_code=400, detail=f"Answer too short for {qid}")
        normalized.append({"question_id": qid, "text": text})

    row = TasteResponse(
        user_id=user.id,
        book_id=(body.book_id.strip() if body.book_id else None),
        answers=normalized,
    )
    db.add(row)
    db.commit()
    invalidate_recommender_cache()
    return TasteSubmitOut(ok=True, saved_answers=len(normalized))

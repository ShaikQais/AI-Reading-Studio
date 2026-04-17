from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import BookOut, RecommendationOut
from app.services.recommender import get_recommender

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("", response_model=list[RecommendationOut])
def recommendations(
    limit: int = Query(default=10, ge=1, le=50),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = get_recommender().recommend(user, db, limit=limit, exclude_rated=True)
    out: list[RecommendationOut] = []
    for r in rec:
        b = r["book"]
        out.append(
            RecommendationOut(
                book=BookOut(
                    id=b["id"],
                    title=b["title"],
                    author=b["author"],
                    genre=b["genre"],
                    year=b.get("year"),
                    description=b.get("description", ""),
                    avg_rating_hint=float(b["avg_rating_hint"]) if b.get("avg_rating_hint") is not None else None,
                    content_mode=b.get("content_mode", "legacy"),
                    cover_image_url=b.get("cover_image_url"),
                ),
                hybrid_score=r["hybrid_score"],
                content_score=r["content_score"],
                collaborative_score=r["collaborative_score"],
            )
        )
    return out

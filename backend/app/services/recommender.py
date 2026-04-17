"""Hybrid recommender: TF-IDF content similarity + user-based collaborative filtering."""

from __future__ import annotations

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

from app.config import settings
from app.models import BookRating, ComprehensionAttempt, ReaderReflection, TasteResponse, User
from app.services.books_loader import all_books


def _book_text(b: dict) -> str:
    parts = [b.get("title", ""), b.get("author", ""), b.get("genre", ""), b.get("description", "")]
    return " ".join(parts).lower()


class HybridRecommender:
    def __init__(self) -> None:
        self.books = all_books()
        self.book_ids = [b["id"] for b in self.books]
        self._id_to_idx = {bid: i for i, bid in enumerate(self.book_ids)}
        corpus = [_book_text(b) for b in self.books]
        self.vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2), min_df=1)
        self.book_tfidf = self.vectorizer.fit_transform(corpus) if corpus else None

    def _taste_similarity_scores(self, user_id: int, db) -> np.ndarray:
        """TF–IDF cosine between aggregated taste answers and each book summary."""
        n = len(self.book_ids)
        if self.book_tfidf is None or n == 0:
            return np.zeros(n)

        rows = (
            db.query(TasteResponse)
            .filter(TasteResponse.user_id == user_id)
            .order_by(TasteResponse.created_at.desc())
            .limit(20)
            .all()
        )
        chunks: list[str] = []
        for row in rows:
            for a in row.answers or []:
                if isinstance(a, dict) and a.get("text"):
                    chunks.append(str(a["text"]))

        ref_rows = (
            db.query(ReaderReflection)
            .filter(ReaderReflection.user_id == user_id)
            .order_by(ReaderReflection.created_at.desc())
            .limit(20)
            .all()
        )
        for row in ref_rows:
            for a in row.answers or []:
                if isinstance(a, dict) and a.get("text"):
                    chunks.append(str(a["text"]))
        blob = " ".join(chunks).lower().strip()
        if not blob:
            return np.zeros(n)
        tv = self.vectorizer.transform([blob])
        return cosine_similarity(tv, self.book_tfidf).flatten()

    def _content_scores_for_user(self, user: User, db_ratings: list[BookRating]) -> np.ndarray:
        n = len(self.book_ids)
        if self.book_tfidf is None or n == 0:
            return np.zeros(n)

        fav_genres = [g.strip().lower() for g in (user.favorite_genres or "").split(",") if g.strip()]
        liked_indices: list[int] = []
        weights: list[float] = []
        for r in db_ratings:
            if r.rating >= 4 and r.book_id in self._id_to_idx:
                liked_indices.append(self._id_to_idx[r.book_id])
                weights.append(float(r.rating))

        if liked_indices:
            mat = self.book_tfidf[liked_indices]
            w = np.array(weights).reshape(-1, 1)
            profile = (mat.multiply(w)).sum(axis=0)
            profile = normalize(profile)
            sims = cosine_similarity(profile, self.book_tfidf).flatten()
            return sims

        if fav_genres:
            q = " ".join(fav_genres)
            qv = self.vectorizer.transform([q])
            return cosine_similarity(qv, self.book_tfidf).flatten()

        return np.ones(n) / max(n, 1)

    def _collaborative_scores(self, user_id: int, all_ratings: list[BookRating]) -> np.ndarray:
        n_books = len(self.book_ids)
        if n_books == 0:
            return np.zeros(0)

        users = sorted({r.user_id for r in all_ratings})
        if user_id not in users or len(users) < 2:
            return np.zeros(n_books)

        u_index = {uid: i for i, uid in enumerate(users)}
        matrix = np.zeros((len(users), n_books))
        for r in all_ratings:
            j = self._id_to_idx.get(r.book_id)
            if j is None:
                continue
            i = u_index[r.user_id]
            matrix[i, j] = float(r.rating)

        target = u_index[user_id]
        row = matrix[target]
        if row.sum() == 0:
            return np.zeros(n_books)

        sims = cosine_similarity(matrix)[target]
        others = [i for i in range(len(users)) if i != target]
        if not others:
            return np.zeros(n_books)

        scores = np.zeros(n_books)
        for j_other in others:
            w = max(sims[j_other], 0.0)
            if w <= 0:
                continue
            scores += w * matrix[j_other]

        denom = sims[[i for i in others]].clip(min=0).sum()
        if denom > 0:
            scores /= denom
        return scores / 5.0

    def _genre_comprehension_multipliers(self, user_id: int, db) -> dict[str, float]:
        attempts = db.query(ComprehensionAttempt).filter(ComprehensionAttempt.user_id == user_id).all()
        buckets: dict[str, list[float]] = {}
        for a in attempts:
            b = next((x for x in self.books if x["id"] == a.book_id), None)
            if not b:
                continue
            g = (b.get("genre") or "").strip()
            if not g:
                continue
            buckets.setdefault(g, []).append(float(a.overall_score))
        mult: dict[str, float] = {}
        for g, scores in buckets.items():
            avg = sum(scores) / max(len(scores), 1)
            if avg < 55:
                mult[g] = 0.88
            elif avg >= 80:
                mult[g] = 1.06
            else:
                mult[g] = 1.0
        return mult

    def recommend(
        self,
        user: User,
        db,
        limit: int = 12,
        exclude_rated: bool = True,
    ) -> list[dict]:
        ratings = db.query(BookRating).filter(BookRating.user_id == user.id).all()
        all_ratings = db.query(BookRating).all()

        c = self._content_scores_for_user(user, ratings)
        beta = settings.taste_blend_weight
        if beta > 0:
            taste = self._taste_similarity_scores(user.id, db)
            if taste.sum() > 0:
                taste_n = taste / (taste.max() + 1e-9)
                c = (1.0 - beta) * c + beta * taste_n
        genre_mult = self._genre_comprehension_multipliers(user.id, db)
        for i, b in enumerate(self.books):
            g = (b.get("genre") or "").strip()
            m = genre_mult.get(g, 1.0)
            c[i] *= m
        col = self._collaborative_scores(user.id, all_ratings)

        if col.sum() == 0:
            w1, w2 = 1.0, 0.0
        else:
            w1 = settings.hybrid_content_weight
            w2 = settings.hybrid_collab_weight

        c_n = c / (c.max() + 1e-9) if c.size else c
        col_n = col / (col.max() + 1e-9) if col.size and col.max() > 0 else col
        hybrid = w1 * c_n + w2 * col_n

        rated_ids = {r.book_id for r in ratings} if exclude_rated else set()
        ranked = sorted(range(len(self.book_ids)), key=lambda i: hybrid[i], reverse=True)

        out: list[dict] = []
        for i in ranked:
            bid = self.book_ids[i]
            if exclude_rated and bid in rated_ids:
                continue
            b = self.books[i]
            out.append(
                {
                    "book": b,
                    "hybrid_score": float(hybrid[i]),
                    "content_score": float(c_n[i] if c_n.size else 0),
                    "collaborative_score": float(col_n[i] if col_n.size else 0),
                }
            )
            if len(out) >= limit:
                break
        return out


_recommender: HybridRecommender | None = None


def get_recommender() -> HybridRecommender:
    global _recommender
    if _recommender is None:
        _recommender = HybridRecommender()
    return _recommender


def invalidate_recommender_cache() -> None:
    global _recommender
    _recommender = None

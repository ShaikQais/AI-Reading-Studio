"""Semantic similarity via TF-IDF + cosine (NLP baseline from the report) and TextBlob sentiment."""

from __future__ import annotations

import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from textblob import TextBlob


def _token_text(s: str) -> str:
    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def semantic_similarity(a: str, b: str) -> float:
    """Public wrapper for tutor chat scoring."""
    return _semantic_similarity(a, b)


def _semantic_similarity(a: str, b: str) -> float:
    a = _token_text(a)
    b = _token_text(b)
    if not a or not b:
        return 0.0
    try:
        vec = TfidfVectorizer(ngram_range=(1, 2), min_df=1).fit_transform([a, b])
        return float(cosine_similarity(vec[0], vec[1])[0, 0])
    except Exception:
        return 0.0


def _level_from_similarity(sim: float) -> str:
    pct = sim * 100
    if pct >= 80:
        return "Excellent understanding"
    if pct >= 60:
        return "Good understanding"
    return "Needs improvement"


def evaluate_answers(
    questions: list[dict],
    user_answers: list[str],
) -> dict:
    per_q: list[dict] = []
    sims: list[float] = []
    for i, q in enumerate(questions):
        ref = q.get("reference_answer", "")
        ua = user_answers[i] if i < len(user_answers) else ""
        sim = semantic_similarity(ua, ref)
        sims.append(sim)
        pct = round(sim * 100, 1)
        per_q.append(
            {
                "question": q.get("question", ""),
                "your_answer": ua,
                "reference_answer": ref,
                "semantic_similarity": round(sim, 4),
                "score_percent": pct,
                "level": _level_from_similarity(sim),
            }
        )

    overall = float(np.mean(sims)) * 100 if sims else 0.0
    joined = " ".join(user_answers)
    blob = TextBlob(joined)
    pol = float(blob.sentiment.polarity)
    if pol > 0.1:
        sent_label = "positive"
    elif pol < -0.1:
        sent_label = "negative"
    else:
        sent_label = "neutral"

    if overall >= 80:
        fb = "Strong grasp of main ideas. Keep exploring deeper themes in your next read."
    elif overall >= 60:
        fb = "Solid understanding. Revisit key passages you found difficult and try summarizing them in one sentence each."
    else:
        fb = "Review the passage and key terms, then retake the short quiz after a second read."

    return {
        "overall_score": round(overall, 1),
        "per_question": per_q,
        "sentiment_label": sent_label,
        "sentiment_polarity": round(pol, 3),
        "feedback_summary": fb,
    }

"""Load global taste questions from JSON (reading preferences, not book-specific)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "data" / "taste_questions.json"


@lru_cache
def load_taste_questions() -> tuple[dict, ...]:
    if not PATH.exists():
        return tuple()
    data = json.loads(PATH.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return tuple(data)
    return tuple()


def valid_question_ids() -> set[str]:
    return {str(q.get("id", "")).strip() for q in load_taste_questions() if q.get("id")}

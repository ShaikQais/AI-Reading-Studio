"""Load per-book reflection prompts; merge with _default and cap list length."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "data" / "book_reflections.json"
_MAX_QUESTIONS = 6


@lru_cache
def _raw() -> dict:
    if not PATH.exists():
        return {}
    data = json.loads(PATH.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def questions_for_book(book_id: str) -> list[dict]:
    data = _raw()
    default = data.get("_default")
    if not isinstance(default, list):
        default = []
    specific = data.get(book_id)
    if not isinstance(specific, list):
        specific = []
    merged: list[dict] = []
    seen: set[str] = set()
    for q in list(specific) + list(default):
        if not isinstance(q, dict):
            continue
        qid = str(q.get("id", "")).strip()
        if not qid or qid in seen:
            continue
        seen.add(qid)
        merged.append(q)
        if len(merged) >= _MAX_QUESTIONS:
            break
    return merged


def valid_question_ids_for_book(book_id: str) -> set[str]:
    return {str(q.get("id", "")).strip() for q in questions_for_book(book_id) if q.get("id")}

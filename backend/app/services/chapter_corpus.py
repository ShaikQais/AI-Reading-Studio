from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data" / "corpus"


def corpus_slug_for_book(book: dict) -> str | None:
    return book.get("corpus_slug")


def chapter_text_path(slug: str, chapter_index: int) -> Path:
    return CORPUS / slug / f"ch_{chapter_index:03d}.txt"


def chapter_meta_path(slug: str) -> Path:
    return CORPUS / slug / "chapters_meta.json"


def load_chapter_text(slug: str, chapter_index: int) -> str:
    p = chapter_text_path(slug, chapter_index)
    if not p.exists():
        return ""
    return p.read_text(encoding="utf-8")


def load_chapter_meta(slug: str) -> list[dict]:
    p = chapter_meta_path(slug)
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))

import json
from functools import lru_cache
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "books.json"


@lru_cache
def load_books_raw() -> tuple[dict, ...]:
    if not DATA_PATH.exists():
        return tuple()
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return tuple(data)
    return tuple()


def book_by_id(book_id: str) -> dict | None:
    for b in load_books_raw():
        if b.get("id") == book_id:
            return b
    return None


def all_books() -> list[dict]:
    return list(load_books_raw())


def catalog_facets() -> dict[str, list[str]]:
    """Distinct genres and content modes for filter UI."""
    books = all_books()
    genres = sorted({(b.get("genre") or "").strip() for b in books if (b.get("genre") or "").strip()})
    modes = sorted({(b.get("content_mode") or "legacy").strip() for b in books})
    return {"genres": genres, "content_modes": modes}


def filter_books(
    books: list[dict],
    *,
    q: str | None = None,
    genre: str | None = None,
    content_mode: str | None = None,
    year_min: int | None = None,
    year_max: int | None = None,
    author: str | None = None,
) -> list[dict]:
    """Narrow the in-memory catalog; all filters combine (AND)."""
    out = books
    if genre and genre.strip():
        g = genre.strip().lower()
        out = [b for b in out if (b.get("genre") or "").strip().lower() == g]
    if content_mode and content_mode.strip():
        cm = content_mode.strip().lower()
        out = [b for b in out if (b.get("content_mode") or "legacy").strip().lower() == cm]
    if year_min is not None:
        out = [b for b in out if b.get("year") is not None and int(b["year"]) >= year_min]
    if year_max is not None:
        out = [b for b in out if b.get("year") is not None and int(b["year"]) <= year_max]
    if author and author.strip():
        al = author.strip().lower()
        out = [b for b in out if al in (b.get("author") or "").lower()]
    if q and q.strip():
        ql = q.strip().lower()
        out = [
            b
            for b in out
            if ql in (b.get("title") or "").lower()
            or ql in (b.get("author") or "").lower()
            or ql in (b.get("genre") or "").lower()
            or ql in (b.get("description") or "").lower()
        ]
    return out

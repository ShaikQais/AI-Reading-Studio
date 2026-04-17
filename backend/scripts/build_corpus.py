"""
Download public-domain texts from Project Gutenberg (cache/epub mirrors)
and write chapter files under backend/data/corpus/<book_slug>/ch_XXX.txt

  python scripts/build_corpus.py
"""

from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus"

BOOKS = [
    {
        "slug": "pride_and_prejudice",
        "url": "https://www.gutenberg.org/cache/epub/1342/pg1342.txt",
        "split": "roman",
    },
    {
        "slug": "sense_and_sensibility",
        "url": "https://www.gutenberg.org/cache/epub/161/pg161.txt",
        "split": "roman",
    },
    {
        "slug": "emma",
        "url": "https://www.gutenberg.org/cache/epub/158/pg158.txt",
        "split": "roman",
    },
    {
        "slug": "mansfield_park",
        "url": "https://www.gutenberg.org/cache/epub/141/pg141.txt",
        "split": "roman",
    },
    {
        "slug": "persuasion",
        "url": "https://www.gutenberg.org/cache/epub/105/pg105.txt",
        "split": "roman",
    },
    {
        "slug": "alice_in_wonderland",
        "url": "https://www.gutenberg.org/cache/epub/11/pg11.txt",
        "split": "roman",
    },
    {
        "slug": "wizard_of_oz",
        "url": "https://www.gutenberg.org/cache/epub/55/pg55.txt",
        "split": "baum",
    },
]


def split_chapters_baum(text: str) -> list[tuple[str, str]]:
    """Baum Gutenberg texts: 'Chapter I' then 'The Cyclone' on the next line."""
    text = text.replace("\r\n", "\n")
    m = re.search(r"^Chapter\s+I\s*$", text, re.MULTILINE | re.IGNORECASE)
    if m:
        text = text[m.start() :]
    pattern = re.compile(r"(?=^Chapter\s+[IVXLCDM]+\s*$)", re.MULTILINE | re.IGNORECASE)
    parts = pattern.split(text)
    out: list[tuple[str, str]] = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        lines = p.split("\n")
        if len(lines) < 3:
            continue
        roman = lines[0].strip()
        subtitle = lines[1].strip()
        if not re.match(r"^Chapter\s+[IVXLCDM]+$", roman, re.IGNORECASE):
            continue
        body = "\n".join(lines[2:]).strip()
        if len(body) < 500:
            continue
        title = f"{roman} — {subtitle}"
        out.append((title, body))
    return out


def strip_gutenberg_boilerplate(text: str) -> str:
    text = text.replace("\r\n", "\n")
    low = text.lower()
    a = low.find("*** start of the project gutenberg ebook")
    b = low.find("*** end of the project gutenberg ebook")
    if a != -1 and b != -1:
        text = text[a:b]
    return text.strip()


_ROMAN_HDR = re.compile(r"(?m)^(CHAPTER|Chapter)\s+([IVXLCDM]+)\.?\s*\]?\s*$", re.IGNORECASE)


def trim_to_first_substantive_chapter(text: str, min_words: int = 400) -> str:
    """Skip Gutenberg TOC rows where 'CHAPTER I' is immediately followed by 'CHAPTER II' with almost no prose."""
    matches = list(_ROMAN_HDR.finditer(text))
    for i, m in enumerate(matches):
        if m.group(2).upper() != "I":
            continue
        start_body = m.end()
        next_start = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start_body:next_start].strip()
        if len(body.split()) >= min_words:
            return text[m.start() :]
    return text


def split_chapters_roman(text: str) -> list[tuple[str, str]]:
    """Handles CHAPTER II., Chapter I.], Mansfield-style 'CHAPTER I' without a period, and TOC junk."""
    text = text.replace("\r\n", "\n")
    text = trim_to_first_substantive_chapter(text)
    pattern = re.compile(
        r"(?=^(?:Chapter|CHAPTER)\s+[IVXLCDM]+\.?\s*\]?\s*$)",
        re.MULTILINE | re.IGNORECASE,
    )
    parts = pattern.split(text)
    out: list[tuple[str, str]] = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        m2 = re.match(r"^((?:Chapter|CHAPTER)\s+[IVXLCDM]+\.?\s*\]?)", p, re.IGNORECASE)
        if not m2:
            continue
        title = re.sub(r"\]+$", "", m2.group(1)).strip()
        body = p[m2.end() :].strip()
        if len(body) < 500:
            continue
        out.append((title, body))
    return out


def split_chapters_numbered(text: str) -> list[tuple[str, str]]:
    """Baum / Oz: headings like '1.\\nThe Cyclone' or '1. The Cyclone'."""
    text = text.replace("\r\n", "\n")
    m = re.search(r"^1\.\s+The Cyclone", text, re.MULTILINE | re.IGNORECASE)
    if m:
        text = text[m.start() :]
    pattern = re.compile(r"(?=^\d+\.\s+[A-Za-z].+$)", re.MULTILINE)
    parts = pattern.split(text)
    out: list[tuple[str, str]] = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        first = p.split("\n", 1)[0].strip()
        body = p.split("\n", 1)[1].strip() if "\n" in p else ""
        if not re.match(r"^\d+\.\s+", first) or len(body) < 500:
            continue
        out.append((first, body))
    return out


def fetch(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "QaisReadingCorpusBot/1.0 (educational; local)"},
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read().decode("utf-8", errors="replace")


def write_book(slug: str, chapters: list[tuple[str, str]], max_chapters: int = 12) -> None:
    d = CORPUS / slug
    d.mkdir(parents=True, exist_ok=True)
    meta = []
    for i, (title, body) in enumerate(chapters[:max_chapters]):
        fn = d / f"ch_{i:03d}.txt"
        header = f"{title}\n\n"
        fn.write_text(header + body.strip() + "\n", encoding="utf-8")
        wc = len(body.split())
        meta.append({"index": i, "title": title, "word_count": wc})
    (d / "chapters_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(slug, "wrote", len(meta), "chapters; words:", [m["word_count"] for m in meta])


def main() -> None:
    CORPUS.mkdir(parents=True, exist_ok=True)
    for spec in BOOKS:
        slug = spec["slug"]
        raw = fetch(spec["url"])
        body = strip_gutenberg_boilerplate(raw)
        if spec["split"] == "roman":
            ch = split_chapters_roman(body)
        elif spec["split"] == "baum":
            ch = split_chapters_baum(body)
        else:
            ch = split_chapters_numbered(body)
        if not ch:
            print("WARN no chapters", slug, "body sample:", body[:400].replace("\n", " "))
            continue
        write_book(slug, ch, max_chapters=12)


if __name__ == "__main__":
    main()

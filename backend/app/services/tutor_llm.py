"""Optional LLM polish for chapter tutor lines (keeps curated facts as guardrails)."""

from __future__ import annotations

from app.config import settings
from app.services.llm_client import chat_completion


def polish_opening(book_title: str, chapter_title: str, static_opening: str, excerpt: str) -> str:
    if not settings.llm_enabled:
        return static_opening
    excerpt = excerpt[:1200]
    system = (
        "You are a warm, concise reading companion in a chat app. "
        "Rewrite the OPENING in a natural, friendly voice. Keep the same intent and energy; do not add spoilers. "
        "2–4 short sentences. No bullet lists. No emojis unless already present."
    )
    user = (
        f"BOOK: {book_title}\nCHAPTER: {chapter_title}\n\n"
        f"OPENING TO REWRITE:\n{static_opening}\n\n"
        f"CHAPTER BEGINNING (for tone only):\n{excerpt}"
    )
    out = chat_completion([{"role": "system", "content": system}, {"role": "user", "content": user}])
    return out if out else static_opening


def rewrite_hint(
    book_title: str,
    chapter_title: str,
    question: str,
    user_answer: str,
    guide_hint: str,
    excerpt: str,
) -> str:
    if not settings.llm_enabled:
        return guide_hint
    excerpt = excerpt[:900]
    system = (
        "You are a patient literature tutor in chat form. The student missed a recall question. "
        "You MUST keep the factual guidance of GUIDE HINT—rephrase it warmly, add one nudge tied to the excerpt, "
        "stay under 130 words, conversational, no spoilers beyond the guide, no shame."
    )
    user = (
        f"BOOK: {book_title}\nCHAPTER: {chapter_title}\n\n"
        f"QUESTION:\n{question}\n\nSTUDENT ANSWER:\n{user_answer}\n\n"
        f"GUIDE HINT (do not contradict):\n{guide_hint}\n\n"
        f"EXCERPT (context):\n{excerpt}"
    )
    out = chat_completion([{"role": "system", "content": system}, {"role": "user", "content": user}])
    return out if out else guide_hint


def rewrite_praise(
    book_title: str,
    chapter_title: str,
    question: str,
    user_answer: str,
    guide_praise: str,
) -> str:
    if not settings.llm_enabled:
        return guide_praise
    system = (
        "You are an encouraging reading tutor. The student answered well enough. "
        "Rewrite PRAISE_GUIDE in a warm, specific way—react to one detail they said if possible. "
        "2 short sentences max. No bullet lists."
    )
    user = (
        f"BOOK: {book_title}\nCHAPTER: {chapter_title}\n\nQUESTION:\n{question}\n\n"
        f"STUDENT ANSWER:\n{user_answer}\n\nPRAISE_GUIDE:\n{guide_praise}"
    )
    out = chat_completion([{"role": "system", "content": system}, {"role": "user", "content": user}])
    return out if out else guide_praise


def rewrite_closing(book_title: str, chapter_title: str, static_closing: str) -> str:
    if not settings.llm_enabled:
        return static_closing
    system = (
        "You are a friendly reading companion. Rewrite the closing line briefly before they continue reading. "
        "1–2 sentences, same meaning as the draft, natural tone."
    )
    user = f"BOOK: {book_title}\nCHAPTER: {chapter_title}\n\nCLOSING DRAFT:\n{static_closing}"
    out = chat_completion([{"role": "system", "content": system}, {"role": "user", "content": user}])
    return out if out else static_closing


def rewrite_next_prompt(next_prompt: str, book_title: str, chapter_title: str) -> str:
    if not settings.llm_enabled:
        return next_prompt
    system = (
        "You are a reading tutor. Rephrase the next question in a natural chat tone—same meaning, "
        "one short paragraph, no preamble like 'Here is the question'."
    )
    user = f"BOOK: {book_title}\nCHAPTER: {chapter_title}\n\nNEXT QUESTION:\n{next_prompt}"
    out = chat_completion([{"role": "system", "content": system}, {"role": "user", "content": user}])
    return out if out else next_prompt

from __future__ import annotations

from app.services.comprehension import semantic_similarity
from app.services.tutor_bank import get_script_for_chapter


def evaluate_turn(user_answer: str, turn: dict) -> tuple[bool, float]:
    ref = turn.get("reference_answer", "")
    sim = semantic_similarity(user_answer, ref)
    min_s = float(turn.get("min_similarity", 0.24))
    accepted = sim >= min_s
    if not accepted:
        needles = [x.lower() for x in turn.get("must_include_any", []) if x]
        low = user_answer.lower()
        if needles and any(n in low for n in needles):
            accepted = True
    return accepted, sim


def build_tutor_payload(slug: str, chapter_index: int, chapter_title: str, chapter_text: str) -> dict:
    script = get_script_for_chapter(slug, chapter_index, chapter_title, chapter_text)
    return {
        "opening": script["opening"],
        "closing": script.get("closing", "Open the next chapter whenever you are ready."),
        "turns_public": [{"prompt": t["prompt"]} for t in script["turns"]],
        "turns_full": script["turns"],
        "total_steps": len(script["turns"]),
    }

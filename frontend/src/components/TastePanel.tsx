import { type FormEvent, useEffect, useState } from "react";
import api from "../api";
import { formatAxiosError } from "../apiErrors";

type TasteQuestion = { id: string; prompt: string; placeholder: string };

/** Global preference prompts—aggregated TF–IDF text for hybrid recommendations (not graded). */
export default function TastePanel({
  bookId,
  onSaved,
}: {
  bookId?: string | null;
  onSaved?: () => void;
}) {
  const [questions, setQuestions] = useState<TasteQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const { data } = await api.get<TasteQuestion[]>("/taste/questions");
        if (!cancelled) {
          setQuestions(data);
          setAnswers(Object.fromEntries(data.map((q) => [q.id, ""])));
        }
      } catch (e) {
        if (!cancelled) setErr(formatAxiosError(e, "Could not load preference questions."));
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setErr(null);
    setMsg(null);
    const payload = questions
      .map((q) => ({ question_id: q.id, text: (answers[q.id] ?? "").trim() }))
      .filter((a) => a.text.length >= 2);
    if (payload.length === 0) {
      setErr("Add at least one answer (two or more characters) so we can learn your taste.");
      return;
    }
    setBusy(true);
    try {
      await api.post("/taste/responses", {
        book_id: bookId ?? undefined,
        answers: payload,
      });
      setMsg("Saved. “For you” picks will reflect this on refresh.");
      onSaved?.();
    } catch (e) {
      setErr(formatAxiosError(e, "Could not save."));
    } finally {
      setBusy(false);
    }
  }

  if (err && questions.length === 0) {
    return (
      <section className="panel">
        <p className="error small">{err}</p>
      </section>
    );
  }

  if (questions.length === 0) {
    return (
      <section className="panel">
        <p className="muted small">Loading preference questions…</p>
      </section>
    );
  }

  return (
    <section className="panel taste-panel">
      <form className="form taste-form" onSubmit={(e) => void submit(e)}>
        <h2>Shape your recommendations</h2>
        <p className="muted small">
          These answers are <strong>not</strong> graded like comprehension checks. We combine them into a
          taste profile and match it to book descriptions for the hybrid recommender—alongside your
          ratings and quizzes.
        </p>
        {questions.map((q) => (
          <label key={q.id}>
            {q.prompt}
            <textarea
              rows={2}
              placeholder={q.placeholder}
              value={answers[q.id] ?? ""}
              onChange={(e) => setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))}
            />
          </label>
        ))}
        {err && <div className="error small">{err}</div>}
        {msg && <p className="taste-saved-msg">{msg}</p>}
        <button className="btn primary" type="submit" disabled={busy}>
          {busy ? "Saving…" : "Save reading taste"}
        </button>
      </form>
    </section>
  );
}

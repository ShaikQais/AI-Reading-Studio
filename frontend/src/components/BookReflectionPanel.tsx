import { type FormEvent, useEffect, useState } from "react";
import api from "../api";
import { formatAxiosError } from "../apiErrors";

type ReflectionQuestion = { id: string; prompt: string; placeholder: string };

/** Book-specific reflective prompts—free text folded into the same TF–IDF taste blob as global preferences. */
export default function BookReflectionPanel({
  bookId,
  onSaved,
}: {
  bookId: string;
  onSaved?: () => void;
}) {
  const [questions, setQuestions] = useState<ReflectionQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const { data } = await api.get<ReflectionQuestion[]>(`/books/${bookId}/reflection-questions`);
        if (!cancelled) {
          setQuestions(data);
          setAnswers(Object.fromEntries(data.map((q) => [q.id, ""])));
        }
      } catch (e) {
        if (!cancelled) setErr(formatAxiosError(e, "Could not load reflection questions."));
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [bookId]);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setErr(null);
    setMsg(null);
    const payload = questions
      .map((q) => ({ question_id: q.id, text: (answers[q.id] ?? "").trim() }))
      .filter((a) => a.text.length >= 2);
    if (payload.length === 0) {
      setErr("Answer at least one prompt (two or more characters) so we can tune suggestions to how this book landed for you.");
      return;
    }
    setBusy(true);
    try {
      await api.post(`/books/${bookId}/reflection-responses`, { answers: payload });
      setMsg("Saved. Recommendations can use this alongside your global taste notes.");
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
        <p className="muted small">Loading reflection prompts…</p>
      </section>
    );
  }

  return (
    <section className="panel taste-panel book-reflection-panel">
      <form className="form taste-form" onSubmit={(e) => void submit(e)}>
        <h2>Reflect on this title</h2>
        <p className="muted small">
          These prompts are tied to <strong>this book</strong>—themes, choices, how it felt—not scored like the quiz.
          Your answers join your taste profile to steer “for you” picks.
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
          {busy ? "Saving…" : "Save reflections"}
        </button>
      </form>
    </section>
  );
}

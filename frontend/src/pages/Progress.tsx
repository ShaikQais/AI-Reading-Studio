import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api";

type Row = {
  kind?: string;
  book_id: string;
  book_title: string;
  overall_score: number;
  created_at: string;
  sentiment_label: string;
  chapter_index?: number | null;
  detail?: string | null;
};

export default function Progress() {
  const [rows, setRows] = useState<Row[]>([]);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    (async () => {
      try {
        const { data } = await api.get<Row[]>("/progress");
        setRows(data);
      } catch {
        setErr("Could not load progress.");
      }
    })();
  }, []);

  return (
    <div className="page">
      <h1>Comprehension progress</h1>
      <p className="lede">Every quiz attempt is stored with hybrid-score refresh so recommendations can react to your learning journey.</p>
      {err && <div className="error banner">{err}</div>}
      {rows.length === 0 ? (
        <p className="muted">Complete a quiz from any book to see your timeline here.</p>
      ) : (
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Type</th>
                <th>Book</th>
                <th>Score</th>
                <th>Sentiment</th>
                <th>When</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={`${r.kind ?? "quiz"}-${r.book_id}-${r.created_at}-${r.chapter_index ?? ""}`}>
                  <td>{r.kind === "chapter_chat" ? "Chapter chat" : "Quiz"}</td>
                  <td>
                    {r.book_title}
                    {r.chapter_index != null ? (
                      <div className="muted small">Chapter index {r.chapter_index}</div>
                    ) : null}
                    {r.detail ? <div className="muted small">{r.detail}</div> : null}
                  </td>
                  <td>{r.overall_score}%</td>
                  <td>{r.sentiment_label}</td>
                  <td>{new Date(r.created_at).toLocaleString()}</td>
                  <td>
                    <Link className="btn ghost" to={`/book/${r.book_id}`}>
                      Review
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

import { type FormEvent, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import BookFavoriteButton from "../components/BookFavoriteButton";
import BookCover from "../components/BookCover";
import BookReflectionPanel from "../components/BookReflectionPanel";
import TastePanel from "../components/TastePanel";
import api from "../api";
import { formatAxiosError } from "../apiErrors";
import ChapterReading from "./ChapterReading";

type ChapterMeta = { index: number; title: string; word_count: number };

type BookDetail = {
  id: string;
  title: string;
  author: string;
  genre: string;
  description: string;
  content_mode: string;
  chapters: ChapterMeta[];
  comprehension_passage: string;
  questions: { question: string }[];
  reading_note?: string | null;
  external_read_url?: string | null;
  cover_image_url?: string | null;
  external_link_label?: string | null;
};

type CompResult = {
  overall_score: number;
  per_question: {
    question: string;
    your_answer: string;
    score_percent: number;
    level: string;
  }[];
  sentiment_label: string;
  sentiment_polarity: number;
  feedback_summary: string;
};

export default function BookDetail() {
  const { id } = useParams();
  const [book, setBook] = useState<BookDetail | null>(null);
  const [rating, setRating] = useState(5);
  const [answers, setAnswers] = useState<string[]>([]);
  const [result, setResult] = useState<CompResult | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [readyForQuiz, setReadyForQuiz] = useState(false);

  useEffect(() => {
    if (!id) return;
    let cancelled = false;
    (async () => {
      try {
        const { data } = await api.get<BookDetail>(`/books/${id}`);
        if (!cancelled) {
          setBook(data);
          setAnswers(data.questions.map(() => ""));
          setResult(null);
          setReadyForQuiz(false);
        }
      } catch (e) {
        if (!cancelled) setErr(formatAxiosError(e, "Book not found."));
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [id]);

  async function submitRating() {
    if (!id) return;
    setErr(null);
    try {
      await api.post(`/books/${id}/rate`, { rating });
    } catch {
      setErr("Could not save rating.");
    }
  }

  async function submitQuiz(e: FormEvent) {
    e.preventDefault();
    if (!id || !book) return;
    setErr(null);
    try {
      const { data } = await api.post<CompResult>(`/books/${id}/comprehension`, { answers });
      setResult(data);
    } catch {
      setErr("Submit every answer. The server expects one answer per question.");
    }
  }

  if (!book) {
    return (
      <div className="page">
        <p className="muted">{err ?? "Loading…"}</p>
        <Link to="/">Back</Link>
      </div>
    );
  }

  if (book.content_mode === "chapters") {
    return (
      <div className="page narrow">
        <Link className="back" to="/">
          ← Back to desk
        </Link>
        <section className="panel">
          <h2>Rate this title</h2>
          <p className="muted small">Ratings still train the collaborative part of recommendations.</p>
          <div className="row tight">
            <label>
              Stars (1–5)
              <input type="number" min={1} max={5} value={rating} onChange={(e) => setRating(Number(e.target.value))} />
            </label>
            <button type="button" className="btn secondary" onClick={() => void submitRating()}>
              Save rating
            </button>
            <BookFavoriteButton bookId={id!} />
          </div>
        </section>
        <ChapterReading book={book} bookId={id!} />
        <BookReflectionPanel bookId={id!} />
        <TastePanel bookId={id!} />
      </div>
    );
  }

  if (book.content_mode === "external") {
    const linkLabel = book.external_link_label?.trim() || "Open reading page";
    const readUrl = book.external_read_url?.trim();
    return (
      <div className="page narrow">
        <Link className="back" to="/">
          ← Back to desk
        </Link>
        <section className="panel">
          <h2>Rate this title</h2>
          <p className="muted small">Ratings power the collaborative part of the hybrid model.</p>
          <div className="row tight">
            <label>
              Stars (1–5)
              <input type="number" min={1} max={5} value={rating} onChange={(e) => setRating(Number(e.target.value))} />
            </label>
            <button type="button" className="btn secondary" onClick={() => void submitRating()}>
              Save rating
            </button>
            <BookFavoriteButton bookId={id!} />
          </div>
        </section>

        <header className="book-head external-book-head">
          <div className="external-cover-wrap">
            <BookCover variant="banner" title={book.title} url={book.cover_image_url} />
          </div>
          <div className="external-book-meta">
            <p className="kicker">{book.genre}</p>
            <h1>{book.title}</h1>
            <p className="muted">{book.author}</p>
            <p className="lede">{book.description}</p>
            {book.reading_note && <p className="legal-note">{book.reading_note}</p>}
          </div>
        </header>

        <section className="panel external-read-panel">
          <h2>Read elsewhere</h2>
          <p className="muted small">
            We cannot host most in-copyright books. Use the link below (or your library’s app), read in another tab or
            device, then come back here when you are ready for the comprehension check.
          </p>
          {readUrl ? (
            <p className="external-read-actions">
              <a className="btn primary external-read-link" href={readUrl} target="_blank" rel="noopener noreferrer">
                {linkLabel}
              </a>
            </p>
          ) : (
            <p className="error small">No read URL configured for this title yet.</p>
          )}
          {!readyForQuiz ? (
            <>
              <button type="button" className="btn secondary" onClick={() => setReadyForQuiz(true)}>
                I’m done reading — show the questions
              </button>
              <p className="muted small" style={{ marginTop: "0.75rem" }}>
                Tap this after you finish (or pause) your off-site reading session, then answer from memory.
              </p>
            </>
          ) : (
            <p className="muted small" style={{ marginTop: "0.75rem" }}>
              Questions are open below—answer from what you read.
            </p>
          )}
        </section>

        {readyForQuiz && book.comprehension_passage && (
          <section className="panel">
            <h2>Optional reminder</h2>
            <div className="passage">{book.comprehension_passage}</div>
          </section>
        )}

        {readyForQuiz && (
          <section className="panel">
            <h2>Comprehension check</h2>
            <p className="muted small">
              Answers are scored with TF–IDF semantic similarity against educator-style references, plus TextBlob
              sentiment for tone.
            </p>
            {book.questions.length === 0 ? (
              <p className="muted">No quiz questions are configured for this title yet.</p>
            ) : (
              <form className="form" onSubmit={submitQuiz}>
                {book.questions.map((q, i) => (
                  <label key={i}>
                    {q.question}
                    <textarea
                      rows={3}
                      value={answers[i] ?? ""}
                      onChange={(e) => {
                        const next = [...answers];
                        next[i] = e.target.value;
                        setAnswers(next);
                      }}
                      required
                    />
                  </label>
                ))}
                {err && <div className="error">{err}</div>}
                <button className="btn primary" type="submit">
                  Submit answers
                </button>
              </form>
            )}
          </section>
        )}

        {result && (
          <section className="panel success">
            <h2>Your results</h2>
            <p className="score-big">{result.overall_score}% overall</p>
            <p>
              Sentiment: <strong>{result.sentiment_label}</strong> (polarity {result.sentiment_polarity})
            </p>
            <p>{result.feedback_summary}</p>
            <ul className="breakdown">
              {result.per_question.map((pq, idx) => (
                <li key={idx}>
                  <div className="muted small">{pq.question}</div>
                  <div>
                    Score {pq.score_percent}% — {pq.level}
                  </div>
                </li>
              ))}
            </ul>
          </section>
        )}

        <BookReflectionPanel bookId={id!} />
        <TastePanel bookId={id!} />
      </div>
    );
  }

  return (
    <div className="page narrow">
      <Link className="back" to="/">
        ← Back to desk
      </Link>
      <header
        className={book.cover_image_url ? "book-head external-book-head" : "book-head"}
      >
        {book.cover_image_url ? (
          <div className="external-cover-wrap">
            <BookCover variant="banner" title={book.title} url={book.cover_image_url} />
          </div>
        ) : null}
        <div>
          <p className="kicker">{book.genre}</p>
          <h1>{book.title}</h1>
          <p className="muted">{book.author}</p>
          <p className="lede">{book.description}</p>
        </div>
      </header>

      <section className="panel">
        <h2>Rate this title</h2>
        <p className="muted small">Ratings power the collaborative part of the hybrid model.</p>
        <div className="row tight">
          <label>
            Stars (1–5)
            <input type="number" min={1} max={5} value={rating} onChange={(e) => setRating(Number(e.target.value))} />
          </label>
          <button type="button" className="btn secondary" onClick={() => void submitRating()}>
            Save rating
          </button>
          <BookFavoriteButton bookId={id!} />
        </div>
      </section>

      <section className="panel">
        <h2>Reading passage</h2>
        <div className="passage">{book.comprehension_passage}</div>
      </section>

      <section className="panel">
        <h2>Comprehension check</h2>
        <p className="muted small">
          Answers are scored with TF–IDF semantic similarity against educator-style references, plus TextBlob sentiment
          for tone.
        </p>
        <form className="form" onSubmit={submitQuiz}>
          {book.questions.map((q, i) => (
            <label key={i}>
              {q.question}
              <textarea
                rows={3}
                value={answers[i] ?? ""}
                onChange={(e) => {
                  const next = [...answers];
                  next[i] = e.target.value;
                  setAnswers(next);
                }}
                required
              />
            </label>
          ))}
          {err && <div className="error">{err}</div>}
          <button className="btn primary" type="submit">
            Submit answers
          </button>
        </form>
      </section>

      {result && (
        <section className="panel success">
          <h2>Your results</h2>
          <p className="score-big">{result.overall_score}% overall</p>
          <p>
            Sentiment: <strong>{result.sentiment_label}</strong> (polarity {result.sentiment_polarity})
          </p>
          <p>{result.feedback_summary}</p>
          <ul className="breakdown">
            {result.per_question.map((pq, idx) => (
              <li key={idx}>
                <div className="muted small">{pq.question}</div>
                <div>
                  Score {pq.score_percent}% — {pq.level}
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}

      <BookReflectionPanel bookId={id!} />
      <TastePanel bookId={id!} />
    </div>
  );
}

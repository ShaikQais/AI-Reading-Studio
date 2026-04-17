import { useCallback, useEffect, useState } from "react";
import BookCover from "../components/BookCover";
import api from "../api";

type ChapterMeta = { index: number; title: string; word_count: number };

type BookHead = {
  id: string;
  title: string;
  author: string;
  genre: string;
  description: string;
  content_mode: string;
  chapters: ChapterMeta[];
  reading_note?: string | null;
  cover_image_url?: string | null;
};

type ChatMsg = { role: "tutor" | "user"; text: string };

type TutorStart = {
  session_id: string;
  opening: string;
  closing: string;
  turns: { prompt: string }[];
  total_steps: number;
};

type TutorReply = {
  accepted: boolean;
  similarity: number;
  tutor_messages: { role: string; text: string }[];
  step_index: number;
  chapter_complete: boolean;
  next_prompt: string | null;
};

export default function ChapterReading({ book, bookId }: { book: BookHead; bookId: string }) {
  const [chapterIndex, setChapterIndex] = useState(0);
  const [title, setTitle] = useState("");
  const [text, setText] = useState("");
  const [loadingText, setLoadingText] = useState(true);
  const [chatOpen, setChatOpen] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMsg[]>([]);
  const [stepIndex, setStepIndex] = useState(0);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [chatEnded, setChatEnded] = useState(false);

  const loadChapter = useCallback(async () => {
    setLoadingText(true);
    setErr(null);
    setChatOpen(false);
    setSessionId(null);
    setMessages([]);
    setStepIndex(0);
    setInput("");
    try {
      const { data } = await api.get<{ index: number; title: string; text: string }>(
        `/books/${bookId}/chapters/${chapterIndex}/text`,
      );
      setTitle(data.title);
      setText(data.text);
    } catch {
      setErr("Could not load chapter text.");
    } finally {
      setLoadingText(false);
    }
  }, [bookId, chapterIndex]);

  useEffect(() => {
    void loadChapter();
  }, [loadChapter]);

  async function startTutor() {
    setBusy(true);
    setErr(null);
    try {
      const { data } = await api.post<TutorStart>(
        `/books/${bookId}/chapters/${chapterIndex}/tutor/start`,
        {},
      );
      setSessionId(data.session_id);
      const opening = data.opening;
      const firstPrompt = data.turns[0]?.prompt ?? "";

      setChatOpen(true);
      setStepIndex(0);
      setChatEnded(false);
      setMessages(() => {
        const row: ChatMsg[] = [{ role: "tutor", text: opening }];
        if (firstPrompt.trim()) {
          row.push({ role: "tutor", text: firstPrompt });
        }
        return row;
      });
    } catch {
      setErr("Could not start the reading companion.");
    } finally {
      setBusy(false);
    }
  }

  async function sendReply() {
    if (!sessionId || !input.trim()) return;
    setBusy(true);
    setErr(null);
    const userText = input.trim();
    setInput("");
    setMessages((m) => [...m, { role: "user", text: userText }]);
    try {
      const { data } = await api.post<TutorReply>(
        `/books/${bookId}/chapters/${chapterIndex}/tutor/${sessionId}/reply`,
        { step_index: stepIndex, message: userText },
      );
      const additions: ChatMsg[] = [];
      for (const x of data.tutor_messages) {
        const t = x.text;
        additions.push({ role: x.role === "user" ? "user" : "tutor", text: t });
      }
      setMessages((m) => [...m, ...additions]);
      if (data.accepted && data.next_prompt) {
        const np = data.next_prompt;
        setMessages((m) => [...m, { role: "tutor", text: np }]);
        setStepIndex((s) => s + 1);
      } else if (data.accepted && data.chapter_complete) {
        setChatEnded(true);
      }
    } catch {
      setErr("Send failed—try again.");
    } finally {
      setBusy(false);
    }
  }

  const wc = book.chapters.find((c) => c.index === chapterIndex)?.word_count;

  return (
    <div className="page chapter-page">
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
          {book.reading_note && <p className="legal-note">{book.reading_note}</p>}
        </div>
      </header>

      <section className="panel">
        <h2>Pick a chapter</h2>
        <div className="chapter-picker">
          <select
            value={chapterIndex}
            onChange={(e) => setChapterIndex(Number(e.target.value))}
            aria-label="Chapter"
          >
            {book.chapters.map((c) => (
              <option key={c.index} value={c.index}>
                {c.title} ({c.word_count.toLocaleString()} words)
              </option>
            ))}
          </select>
          {wc != null && <span className="muted small">{wc.toLocaleString()} words in this file</span>}
        </div>
      </section>

      <section className="panel reader-panel">
        <div className="reader-head">
          <h2>{title || `Chapter ${chapterIndex + 1}`}</h2>
          {loadingText ? (
            <p className="muted">Loading chapter…</p>
          ) : (
            <pre className="chapter-body">{text}</pre>
          )}
        </div>
        <div className="reader-actions">
          <button
            type="button"
            className="btn primary"
            disabled={loadingText || busy}
            onClick={() => void startTutor()}
          >
            I finished this chapter — chat with the tutor
          </button>
          <p className="muted small">
            The companion uses scripted prompts and hints from the server—no browser model required.
          </p>
        </div>
      </section>

      {chatOpen && (
        <section className="panel chat-panel">
          <h2>Chapter companion</h2>
          <div className="chat-log" aria-live="polite">
            {messages.map((m, i) => (
              <div key={i} className={`bubble ${m.role}`}>
                <div className="bubble-label">{m.role === "tutor" ? "Tutor" : "You"}</div>
                <div className="bubble-text">{m.text}</div>
              </div>
            ))}
          </div>
          <div className="chat-input-row">
            <textarea
              rows={2}
              placeholder={chatEnded ? "Chapter debrief complete." : "Type your answer…"}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={busy || chatEnded}
            />
            <button
              type="button"
              className="btn secondary"
              disabled={busy || !input.trim() || chatEnded}
              onClick={() => void sendReply()}
            >
              Send
            </button>
          </div>
        </section>
      )}

      {err && <div className="error banner">{err}</div>}
    </div>
  );
}

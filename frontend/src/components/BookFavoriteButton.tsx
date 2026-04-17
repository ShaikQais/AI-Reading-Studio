import { useEffect, useState } from "react";
import api from "../api";

type SlimBook = { id: string };

/** Favorite / Unfavorite toggle; syncs with GET /books/favorites/list and POST toggle response. */
export default function BookFavoriteButton({ bookId }: { bookId: string }) {
  const [favorited, setFavorited] = useState<boolean | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setFavorited(null);
    void api
      .get<SlimBook[]>("/books/favorites/list")
      .then(({ data }) => {
        if (!cancelled) setFavorited(data.some((b) => b.id === bookId));
      })
      .catch(() => {
        if (!cancelled) setFavorited(false);
      });
    return () => {
      cancelled = true;
    };
  }, [bookId]);

  async function toggle() {
    setBusy(true);
    try {
      const { data } = await api.post<{ favorited: boolean }>(`/books/${bookId}/favorite`);
      setFavorited(data.favorited);
    } finally {
      setBusy(false);
    }
  }

  const label =
    favorited === null ? "Loading…" : busy ? "Saving…" : favorited ? "Unfavorite" : "Favorite";

  return (
    <button type="button" className="btn ghost" disabled={busy || favorited === null} onClick={() => void toggle()}>
      {label}
    </button>
  );
}

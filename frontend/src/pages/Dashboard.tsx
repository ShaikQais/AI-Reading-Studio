import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api";
import BookCover from "../components/BookCover";
import TastePanel from "../components/TastePanel";
import { formatAxiosError } from "../apiErrors";

type Book = {
  id: string;
  title: string;
  author: string;
  genre: string;
  description: string;
  avg_rating_hint: number | null;
  content_mode?: string;
  cover_image_url?: string | null;
};

function bookModeLabel(mode: string | undefined): { text: string; className: string } {
  if (mode === "chapters") {
    return { text: "Read in app (public domain)", className: "content-badge content-badge--inapp" };
  }
  if (mode === "external") {
    return { text: "Licensed — open to buy / borrow", className: "content-badge content-badge--external" };
  }
  return { text: "Quiz on passage", className: "content-badge content-badge--legacy" };
}

function ctaForBook(mode: string | undefined): string {
  if (mode === "chapters") {
    return "Read & chat";
  }
  if (mode === "external") {
    return "Link & quiz";
  }
  return "Read & quiz";
}

type Rec = {
  book: Book;
  hybrid_score: number;
  content_score: number;
  collaborative_score: number;
};

type Facets = { genres: string[]; content_modes: string[] };

function catalogQueryParams(opts: {
  q: string;
  genre: string;
  contentMode: string;
  yearMin: string;
  yearMax: string;
  author: string;
}): Record<string, string | number> {
  const p: Record<string, string | number> = {};
  const qt = opts.q.trim();
  if (qt) p.q = qt;
  if (opts.genre.trim()) p.genre = opts.genre.trim();
  if (opts.contentMode.trim()) p.content_mode = opts.contentMode.trim();
  if (opts.author.trim()) p.author = opts.author.trim();
  const yMin = opts.yearMin.trim();
  const yMax = opts.yearMax.trim();
  if (yMin !== "" && !Number.isNaN(Number(yMin))) p.year_min = Number(yMin);
  if (yMax !== "" && !Number.isNaN(Number(yMax))) p.year_max = Number(yMax);
  return p;
}

function modeOptionLabel(mode: string): string {
  if (mode === "chapters") return "Read in app (public domain)";
  if (mode === "external") return "Licensed — link out";
  return "Quiz on passage";
}

export default function Dashboard() {
  const [recs, setRecs] = useState<Rec[]>([]);
  const [favorites, setFavorites] = useState<Book[]>([]);
  const [catalog, setCatalog] = useState<Book[]>([]);
  const [facets, setFacets] = useState<Facets>({ genres: [], content_modes: [] });
  /** Draft in the search box; applied on submit so we don’t refetch on every keystroke. */
  const [qDraft, setQDraft] = useState("");
  /** Active search terms sent to the API. */
  const [searchQuery, setSearchQuery] = useState("");
  const [genre, setGenre] = useState("");
  const [contentMode, setContentMode] = useState("");
  const [yearMin, setYearMin] = useState("");
  const [yearMax, setYearMax] = useState("");
  const [author, setAuthor] = useState("");
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    void api
      .get<Facets>("/books/facets")
      .then(({ data }) => {
        if (!cancelled) setFacets(data);
      })
      .catch(() => {
        /* facets optional; catalog still loads */
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const loadRecsFavorites = useCallback(async () => {
    setErr(null);
    try {
      const [r, f] = await Promise.all([
        api.get<Rec[]>("/recommendations?limit=8"),
        api.get<Book[]>("/books/favorites/list"),
      ]);
      setRecs(r.data);
      setFavorites(f.data);
    } catch (e) {
      setErr(formatAxiosError(e, "Could not load data. Is the API running on port 8000?"));
    }
  }, []);

  const loadCatalog = useCallback(async () => {
    setErr(null);
    try {
      const params = catalogQueryParams({
        q: searchQuery,
        genre,
        contentMode,
        yearMin,
        yearMax,
        author,
      });
      const { data } = await api.get<Book[]>("/books", { params });
      setCatalog(data);
    } catch (e) {
      setErr(formatAxiosError(e, "Could not load catalog. Is the API running on port 8000?"));
    }
  }, [searchQuery, genre, contentMode, yearMin, yearMax, author]);

  useEffect(() => {
    void loadRecsFavorites();
  }, [loadRecsFavorites]);

  useEffect(() => {
    void loadCatalog();
  }, [loadCatalog]);

  async function refreshAll() {
    await loadRecsFavorites();
    await loadCatalog();
  }

  async function toggleFavorite(id: string) {
    await api.post(`/books/${id}/favorite`);
    void loadRecsFavorites();
  }

  const favoriteIds = useMemo(() => new Set(favorites.map((b) => b.id)), [favorites]);

  return (
    <div className="page">
      <section className="hero">
        <h1>Your reading desk</h1>
        <p className="lede">
          Recommendations blend <strong>content similarity</strong>, <strong>collaborative signals</strong>, and your
          optional <strong>reading-taste notes</strong>. Full public-domain titles read inside the app; licensed
          bestsellers link out—then come back for comprehension checks.
        </p>
      </section>

      {err && <div className="error banner">{err}</div>}

      <section className="panel">
        <div className="panel-head">
          <h2>For you right now</h2>
          <button type="button" className="btn ghost" onClick={() => void refreshAll()}>
            Refresh
          </button>
        </div>
        <div className="grid">
          {recs.map((r) => {
            const modeBadge = bookModeLabel(r.book.content_mode);
            return (
            <article key={r.book.id} className="card card-book">
              <BookCover variant="card" title={r.book.title} url={r.book.cover_image_url} />
              <div className="card-book-body">
                <div className="card-kicker">{r.book.genre}</div>
                <span className={modeBadge.className}>{modeBadge.text}</span>
                <h3>{r.book.title}</h3>
                <div className="muted small">{r.book.author}</div>
                <p className="excerpt">{r.book.description}</p>
                <div className="scores">
                  <span title="Hybrid score">H {(r.hybrid_score * 100).toFixed(0)}%</span>
                  <span title="Content-based component">C {(r.content_score * 100).toFixed(0)}%</span>
                  <span title="Collaborative component">K {(r.collaborative_score * 100).toFixed(0)}%</span>
                </div>
                <div className="row">
                  <Link className="btn primary" to={`/book/${r.book.id}`}>
                    {ctaForBook(r.book.content_mode)}
                  </Link>
                  <button type="button" className="btn ghost" onClick={() => void toggleFavorite(r.book.id)}>
                    {favoriteIds.has(r.book.id) ? "Unfavorite" : "Favorite"}
                  </button>
                </div>
              </div>
            </article>
            );
          })}
        </div>
      </section>

      <section className="panel">
        <div className="panel-head">
          <h2>Your favorites</h2>
        </div>
        {favorites.length === 0 ? (
          <p className="muted">Save books you want to revisit — they appear here as full cards.</p>
        ) : (
          <div className="grid">
            {favorites.map((b) => {
              const modeBadge = bookModeLabel(b.content_mode);
              return (
                <article key={b.id} className="card card-book">
                  <BookCover variant="card" title={b.title} url={b.cover_image_url} />
                  <div className="card-book-body">
                    <div className="card-kicker">{b.genre}</div>
                    <span className={modeBadge.className}>{modeBadge.text}</span>
                    <h3>{b.title}</h3>
                    <div className="muted small">{b.author}</div>
                    <p className="excerpt">{b.description}</p>
                    {b.avg_rating_hint != null && (
                      <div className="muted small">★ {b.avg_rating_hint.toFixed(1)} catalog rating hint</div>
                    )}
                    <div className="row">
                      <Link className="btn primary" to={`/book/${b.id}`}>
                        {ctaForBook(b.content_mode)}
                      </Link>
                      <button type="button" className="btn ghost" onClick={() => void toggleFavorite(b.id)}>
                        Unfavorite
                      </button>
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>

      <section className="panel">
        <div className="panel-head">
          <h2>Catalog &amp; search</h2>
          <form
            className="inline-search"
            onSubmit={(e) => {
              e.preventDefault();
              setSearchQuery(qDraft.trim());
            }}
          >
            <input
              placeholder="Search title, author, genre, description…"
              value={qDraft}
              onChange={(e) => setQDraft(e.target.value)}
            />
            <button className="btn secondary" type="submit">
              Search
            </button>
          </form>
        </div>
        <div className="catalog-filters">
          <label className="filter-field">
            Genre
            <select value={genre} onChange={(e) => setGenre(e.target.value)}>
              <option value="">Any genre</option>
              {facets.genres.map((g) => (
                <option key={g} value={g}>
                  {g}
                </option>
              ))}
            </select>
          </label>
          <label className="filter-field">
            Reading mode
            <select value={contentMode} onChange={(e) => setContentMode(e.target.value)}>
              <option value="">Any mode</option>
              {facets.content_modes.map((m) => (
                <option key={m} value={m}>
                  {modeOptionLabel(m)}
                </option>
              ))}
            </select>
          </label>
          <label className="filter-field">
            Author contains
            <input placeholder="e.g. Austen" value={author} onChange={(e) => setAuthor(e.target.value)} />
          </label>
          <label className="filter-field filter-field--year">
            Year from
            <input
              inputMode="numeric"
              placeholder="1800"
              value={yearMin}
              onChange={(e) => setYearMin(e.target.value)}
            />
          </label>
          <label className="filter-field filter-field--year">
            Year to
            <input
              inputMode="numeric"
              placeholder="2026"
              value={yearMax}
              onChange={(e) => setYearMax(e.target.value)}
            />
          </label>
          <button
            type="button"
            className="btn ghost catalog-filters-clear"
            onClick={() => {
              setGenre("");
              setContentMode("");
              setAuthor("");
              setYearMin("");
              setYearMax("");
              setQDraft("");
              setSearchQuery("");
            }}
          >
            Clear filters
          </button>
        </div>
        <p className="muted small catalog-result-count">
          Showing <strong>{catalog.length}</strong> title{catalog.length === 1 ? "" : "s"}
          {genre || contentMode || author || yearMin || yearMax || searchQuery.trim()
            ? " — adjust filters or search to narrow the list."
            : "."}
        </p>
        <div className="list">
          {catalog.map((b) => {
            const rowBadge = bookModeLabel(b.content_mode);
            return (
            <div key={b.id} className="list-row list-row-book">
              <BookCover variant="thumb" title={b.title} url={b.cover_image_url} />
              <div className="list-row-book-main">
                <strong>{b.title}</strong>
                <span className={rowBadge.className}>{rowBadge.text}</span>
                <div className="muted small">
                  {b.author} · {b.genre}
                  {b.avg_rating_hint != null ? ` · ★ ${b.avg_rating_hint.toFixed(1)} hint` : ""}
                </div>
              </div>
              <div className="row tight">
                <Link className="btn ghost" to={`/book/${b.id}`}>
                  Open
                </Link>
                <button type="button" className="btn ghost" onClick={() => void toggleFavorite(b.id)}>
                  {favoriteIds.has(b.id) ? "Unfavorite" : "Favorite"}
                </button>
              </div>
            </div>
            );
          })}
        </div>
      </section>

      <TastePanel onSaved={() => void loadRecsFavorites()} />
    </div>
  );
}

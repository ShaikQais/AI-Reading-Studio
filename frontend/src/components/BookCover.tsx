import { useState } from "react";

export type CoverVariant = "thumb" | "card" | "banner";

/** Cover art with Open Library URLs or placeholders when missing / broken */
export default function BookCover({
  title,
  url,
  variant = "thumb",
}: {
  title: string;
  url?: string | null;
  variant?: CoverVariant;
}) {
  const [broken, setBroken] = useState(false);
  const trimmed = url?.trim() ?? "";
  const showFallback = !trimmed || broken;

  const variantClass =
    variant === "card"
      ? "book-cover-variant-card"
      : variant === "banner"
        ? "book-cover-variant-banner"
        : "book-cover-variant-thumb";

  const initial = title.trim().slice(0, 1).toUpperCase() || "?";

  if (showFallback) {
    return (
      <div className={`cover-fallback ${variantClass}`} aria-hidden>
        <span>{initial}</span>
      </div>
    );
  }

  return (
    <img
      className={`book-cover-img ${variantClass}`}
      src={trimmed}
      alt={`Cover: ${title}`}
      loading="lazy"
      decoding="async"
      referrerPolicy="no-referrer"
      onError={() => setBroken(true)}
    />
  );
}

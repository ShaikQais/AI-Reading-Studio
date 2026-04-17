import { Link } from "react-router-dom";

export default function HowItWorks() {
  return (
    <div className="page doc-page">
      <p className="back-row">
        <Link className="back" to="/">
          ← Back to Discover
        </Link>
      </p>

      <header className="hero doc-hero">
        <h1>How AI Reading Studio works</h1>
        <p className="lede">
          This app combines <strong>personalized book suggestions</strong>, <strong>reading modes</strong> for different
          kinds of titles, and <strong>optional comprehension-style feedback</strong>. Nothing here replaces a human
          teacher or therapist—the tools are here to support your reading habits.
        </p>
      </header>

      <section className="panel doc-section">
        <h2>1. Your account and what we store</h2>
        <p>
          You sign in with an email and password. The server keeps a profile (name, genre preferences, reading goal),
          your <strong>star ratings</strong>, <strong>favorites</strong>, and <strong>events</strong> such as catalog
          searches and which book pages you open. That history helps recommendations and analytics stay tied to you,
          not to other users’ data.
        </p>
      </section>

      <section className="panel doc-section">
        <h2>2. Three ways titles appear in the catalog</h2>
        <ul className="doc-list">
          <li>
            <strong>Read in app (public domain)</strong> — Full chapter text lives in the app (typically from Project
            Gutenberg). After each chapter you can use a <strong>static scripted tutor</strong>: short checks on plot
            and ideas, without grading you like an exam.
          </li>
          <li>
            <strong>Licensed — link out</strong> — In-copyright books are not hosted here. You follow a catalog link
            (for example to Open Library) to borrow or buy where you live, read in another tab or device, then return
            here for <strong>comprehension questions</strong> based on what you remember.
          </li>
          <li>
            <strong>Quiz on passage (legacy)</strong> — Some titles include a short passage inside the app plus a fixed
            quiz. That flow is useful when the book is represented by an excerpt rather than full chapters or an
            external read link.
          </li>
        </ul>
      </section>

      <section className="panel doc-section">
        <h2>3. How “For you” recommendations are built</h2>
        <p>
          The <strong>Discover</strong> page shows a hybrid score for each suggestion. Several signals are mixed on the
          server:
        </p>
        <ul className="doc-list">
          <li>
            <strong>Content similarity</strong> — Book metadata (title, author, genre, description) is turned into a
            text profile. Your <strong>favorite genres</strong> and <strong>high star ratings</strong> (typically 4–5)
            are used to infer what else might fit. If you have not rated much yet, your stated genres still give the
            model something to match.
          </li>
          <li>
            <strong>Collaborative filtering</strong> — Users who rated books similarly to you contribute to scores for
            titles you have not tried. When there are not enough overlapping ratings, this part may contribute little or
            nothing until more people use the app.
          </li>
          <li>
            <strong>Reading taste &amp; reflections</strong> — Free-text answers from the global taste prompts and from{' '}
            <strong>book-specific reflection</strong> questions are concatenated and compared to the same book text
            profiles using <strong>TF–IDF cosine similarity</strong>. That blend is folded into the content side of the
            hybrid score (server-tunable weight). It is not a personality test—just extra language about what you enjoy
            or how a title landed for you.
          </li>
          <li>
            <strong>Genre adjustments from quizzes</strong> — If your comprehension scores on a genre are consistently
            low or high, the system may slightly down- or up-weight suggestions in that genre so the mix matches how
            well those books have worked for you.
          </li>
        </ul>
        <p className="muted small">
          The exact weights (content vs. collaborative vs. taste) are configured on the server and can change between
          deployments.
        </p>
      </section>

      <section className="panel doc-section">
        <h2>4. Comprehension checks and scoring</h2>
        <p>
          Where a book has quiz questions, your answers are compared to reference phrasing using <strong>semantic
          similarity</strong> (TF–IDF–style vectors, not keyword matching alone). You also get a simple{' '}
          <strong>sentiment / tone</strong> readout to reflect how your answer sounds. Scores are practice feedback, not
          a certificate—and they do not block you from continuing to read.
        </p>
      </section>

      <section className="panel doc-section">
        <h2>5. Chapter tutor (scripted companion)</h2>
        <p>
          On in-app chapter books, the tutor follows a fixed script per chapter: it may ask you to paraphrase, connect
          events, or notice motive. An optional LLM can be enabled on the server for richer dialogue; when it is off,
          responses still follow structured steps. Sessions are saved so you can see progress over time.
        </p>
      </section>

      <section className="panel doc-section">
        <h2>6. Taste notes vs. book reflections</h2>
        <ul className="doc-list">
          <li>
            <strong>Shape your recommendations</strong> — Global prompts about pacing, themes, and mood. Answers feed
            the same taste blob used in hybrid scoring.
          </li>
          <li>
            <strong>Reflect on this title</strong> — Prompts tailored (or defaulted) per book ask how themes or characters
            felt to you. Those answers are stored per book and also merge into the recommendation text profile.
          </li>
        </ul>
      </section>

      <section className="panel doc-section">
        <h2>7. Progress</h2>
        <p>
          The <strong>Progress</strong> page lists recent comprehension attempts and chapter sessions with dates and
          scores so you can revisit how you did over time.
        </p>
      </section>

      <section className="panel doc-section">
        <h2>8. Catalog search and filters</h2>
        <p>
          On Discover you can search by text (title, author, genre, description), filter by <strong>genre</strong>,{' '}
          <strong>reading mode</strong>, <strong>author substring</strong>, and <strong>publication year range</strong>.
          Search hits are logged anonymously for product improvement patterns, not for advertising.
        </p>
      </section>

      <section className="panel doc-section doc-section--last">
        <h2>9. Limitations</h2>
        <p>
          Recommendations can miss your taste; quiz scores depend on how questions are written; external links depend on
          third-party sites. Always follow copyright and licensing rules in your country when reading licensed books.
        </p>
      </section>
    </div>
  );
}

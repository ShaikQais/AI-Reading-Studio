import { type FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import CreatorCredit from "../components/CreatorCredit";
import api from "../api";
import { useAuth } from "../hooks/useAuth";

export default function Register() {
  const { login } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [favoriteGenres, setFavoriteGenres] = useState("Fiction, Science Fiction");
  const [goal, setGoal] = useState(3);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setErr(null);
    setBusy(true);
    try {
      await api.post("/auth/register", {
        email,
        password,
        full_name: fullName,
        favorite_genres: favoriteGenres,
        reading_goal_books_per_month: goal,
      });
      const { data } = await api.post<{ access_token: string }>("/auth/login", { email, password });
      login(data.access_token);
      nav("/");
    } catch {
      setErr("Registration failed. The email may already be in use.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card wide">
        <h1>Create your reader profile</h1>
        <p className="muted">
          Favorite genres seed the content-based part of the hybrid recommender before you add ratings.
        </p>
        <form className="form two-col" onSubmit={onSubmit}>
          <label className="span-2">
            Full name
            <input value={fullName} onChange={(e) => setFullName(e.target.value)} required />
          </label>
          <label>
            Email
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </label>
          <label>
            Password (min 6 characters)
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} minLength={6} required />
          </label>
          <label className="span-2">
            Favorite genres (comma-separated)
            <input value={favoriteGenres} onChange={(e) => setFavoriteGenres(e.target.value)} />
          </label>
          <label>
            Monthly reading goal (books)
            <input type="number" min={1} max={50} value={goal} onChange={(e) => setGoal(Number(e.target.value))} />
          </label>
          {err && <div className="error span-2">{err}</div>}
          <button className="btn primary span-2" type="submit" disabled={busy}>
            {busy ? "Creating…" : "Create account"}
          </button>
        </form>
        <p className="muted small">
          Already registered? <Link to="/login">Sign in</Link>
        </p>
        <CreatorCredit />
      </div>
    </div>
  );
}

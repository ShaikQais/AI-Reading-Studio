import { type FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import CreatorCredit from "../components/CreatorCredit";
import api from "../api";
import { useAuth } from "../hooks/useAuth";

export default function Login() {
  const { login } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setErr(null);
    setBusy(true);
    try {
      const { data } = await api.post<{ access_token: string }>("/auth/login", { email, password });
      login(data.access_token);
      nav("/");
    } catch {
      setErr("Could not sign in. Check your email and password.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <h1>Welcome back</h1>
        <p className="muted">Sign in to get hybrid recommendations and comprehension scoring.</p>
        <form className="form" onSubmit={onSubmit}>
          <label>
            Email
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </label>
          <label>
            Password
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </label>
          {err && <div className="error">{err}</div>}
          <button className="btn primary" type="submit" disabled={busy}>
            {busy ? "Signing in…" : "Sign in"}
          </button>
        </form>
        <p className="muted small">
          New here? <Link to="/register">Create an account</Link>
        </p>
        <CreatorCredit />
      </div>
    </div>
  );
}

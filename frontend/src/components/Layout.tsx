import { NavLink, Outlet } from "react-router-dom";
import CreatorCredit from "./CreatorCredit";
import { useAuth } from "../hooks/useAuth";

export default function Layout() {
  const { logout } = useAuth();

  return (
    <div className="shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark" aria-hidden />
          <div>
            <div className="brand-title">AI Reading Studio</div>
            <div className="brand-sub">Hybrid recommendations · Comprehension feedback</div>
          </div>
        </div>
        <nav className="nav">
          <NavLink to="/" end className={({ isActive }) => (isActive ? "active" : undefined)}>
            Discover
          </NavLink>
          <NavLink to="/progress" className={({ isActive }) => (isActive ? "active" : undefined)}>
            Progress
          </NavLink>
          <NavLink to="/how-it-works" className={({ isActive }) => (isActive ? "active" : undefined)}>
            How it works
          </NavLink>
          <button type="button" className="btn ghost" onClick={logout}>
            Sign out
          </button>
        </nav>
      </header>
      <main className="main">
        <Outlet />
      </main>
      <footer className="site-footer">
        <CreatorCredit />
      </footer>
    </div>
  );
}

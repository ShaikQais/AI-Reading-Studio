import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import BookDetail from "./pages/BookDetail";
import Dashboard from "./pages/Dashboard";
import HowItWorks from "./pages/HowItWorks";
import Login from "./pages/Login";
import Progress from "./pages/Progress";
import Register from "./pages/Register";
import { useAuth } from "./hooks/useAuth";

export default function App() {
  const { token } = useAuth();

  return (
    <Routes>
      <Route path="/login" element={token ? <Navigate to="/" replace /> : <Login />} />
      <Route path="/register" element={token ? <Navigate to="/" replace /> : <Register />} />
      <Route
        path="/"
        element={token ? <Layout /> : <Navigate to="/login" replace />}
      >
        <Route index element={<Dashboard />} />
        <Route path="how-it-works" element={<HowItWorks />} />
        <Route path="book/:id" element={<BookDetail />} />
        <Route path="progress" element={<Progress />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

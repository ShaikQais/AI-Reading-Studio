import axios from "axios";

/** Maps axios/FastAPI failures to readable UI text (not generic “Book not found”). */
export function formatAxiosError(err: unknown, fallback: string): string {
  if (!axios.isAxiosError(err)) {
    return fallback;
  }
  const status = err.response?.status;
  const detail = err.response?.data?.detail;
  const detailStr =
    typeof detail === "string"
      ? detail
      : Array.isArray(detail)
        ? detail
            .map((x: { msg?: string }) => x.msg)
            .filter(Boolean)
            .join(" ")
        : "";

  if (status === 401 || status === 403) {
    return "Please sign in again — your session may have expired.";
  }
  if (status === 404) {
    const d = detailStr.trim();
    if (!d || d === "Not Found") {
      return "API route not found — restart the backend with the latest code (port 8000), or confirm dev/proxy forwards /api to the API.";
    }
    return d;
  }
  if (err.code === "ERR_NETWORK" || err.message?.includes("Network Error")) {
    return "Cannot reach the API. Run the backend on port 8000 and use npm run dev or npm run preview so /api is proxied.";
  }
  if (status != null && status >= 500) {
    return detailStr || `Server error (${status}). Check the API logs.`;
  }
  return detailStr || fallback;
}

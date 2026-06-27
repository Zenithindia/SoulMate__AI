// Centralised API client for the SoulMate AI platform.
// Token is persisted in localStorage and attached to every authed request.

const BASE_URL = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000/api";

const TOKEN_KEY = "soulmate_token";

export const auth = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (t) => localStorage.setItem(TOKEN_KEY, t),
  clear: () => localStorage.removeItem(TOKEN_KEY),
  isLoggedIn: () => Boolean(localStorage.getItem(TOKEN_KEY)),
};

async function request(path, { method = "GET", body, form, auth: needAuth = true } = {}) {
  const headers = {};
  if (needAuth && auth.get()) headers["Authorization"] = `Bearer ${auth.get()}`;

  let payload;
  if (form) {
    payload = form; // FormData — let the browser set the content-type
  } else if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  const res = await fetch(`${BASE_URL}${path}`, { method, headers, body: payload });
  if (res.status === 204) return null;

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = data.detail || data.error || res.statusText;
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  return data;
}

export const api = {
  // --- auth ---
  register: (payload) =>
    request("/auth/register", { method: "POST", body: payload, auth: false }),
  login: (email, password) =>
    request("/auth/login-json", { method: "POST", body: { email, password }, auth: false }),
  me: () => request("/auth/me"),

  // --- profile ---
  getProfile: () => request("/profiles/me"),
  updateProfile: (payload) => request("/profiles/me", { method: "PUT", body: payload }),
  getPreferences: () => request("/profiles/me/preferences"),
  setPreferences: (payload) =>
    request("/profiles/me/preferences", { method: "PUT", body: payload }),
  uploadPhoto: (file) => {
    const fd = new FormData();
    fd.append("file", file);
    return request("/profiles/me/photos", { method: "POST", form: fd });
  },

  // --- discovery / swipe / matches ---
  discovery: (limit = 20) => request(`/discovery?limit=${limit}`),
  swipe: (target_id, action) =>
    request("/swipe", { method: "POST", body: { target_id, action } }),
  matches: () => request("/matches"),
  unmatch: (id) => request(`/matches/${id}`, { method: "DELETE" }),

  // --- chat ---
  messages: (matchId) => request(`/matches/${matchId}/messages`),
  sendMessage: (matchId, body) =>
    request(`/matches/${matchId}/messages`, { method: "POST", body: { body } }),

  // --- matrimony ---
  matrimonySearch: (filters) => {
    const qs = new URLSearchParams(
      Object.entries(filters).filter(([, v]) => v !== "" && v != null)
    ).toString();
    return request(`/matrimony/search?${qs}`);
  },

  // --- quiz ---
  quizQuestions: () => request("/quiz/questions"),
  submitQuiz: (answers) => request("/quiz", { method: "POST", body: { answers } }),

  mediaUrl: (path) => (path ? `${BASE_URL.replace(/\/api$/, "")}${path}` : null),
};

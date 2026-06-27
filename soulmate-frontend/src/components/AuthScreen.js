import { useState } from "react";
import { api, auth } from "../api";

export default function AuthScreen({ onAuthed }) {
  const [mode, setMode] = useState("login"); // login | register
  const [form, setForm] = useState({
    email: "", password: "", display_name: "", gender: "female",
    date_of_birth: "1995-01-01", mode: "both",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  async function submit() {
    setError("");
    setLoading(true);
    try {
      if (mode === "register") {
        const { access_token } = await api.register(form);
        auth.set(access_token);
      } else {
        const { access_token } = await api.login(form.email, form.password);
        auth.set(access_token);
      }
      onAuthed();
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="container">
      <div className="card">
        <h1 className="center">SoulMate AI</h1>
        <p className="muted center" style={{ marginBottom: "1.2rem" }}>
          Dating &amp; Matrimony, powered by compatibility
        </p>

        {error && <div className="alert alert-error">{error}</div>}

        <div className="stack">
          <div>
            <label>Email</label>
            <input type="email" value={form.email} onChange={set("email")} placeholder="you@example.com" />
          </div>
          <div>
            <label>Password</label>
            <input type="password" value={form.password} onChange={set("password")} placeholder="At least 8 characters" />
          </div>

          {mode === "register" && (
            <>
              <div>
                <label>Display name</label>
                <input value={form.display_name} onChange={set("display_name")} placeholder="Your name" />
              </div>
              <div className="row">
                <div>
                  <label>Gender</label>
                  <select value={form.gender} onChange={set("gender")}>
                    <option value="female">Female</option>
                    <option value="male">Male</option>
                    <option value="other">Other</option>
                  </select>
                </div>
                <div>
                  <label>Date of birth</label>
                  <input type="date" value={form.date_of_birth} onChange={set("date_of_birth")} />
                </div>
              </div>
              <div>
                <label>I'm here for</label>
                <select value={form.mode} onChange={set("mode")}>
                  <option value="both">Dating &amp; Marriage</option>
                  <option value="dating">Dating</option>
                  <option value="matrimony">Marriage (Matrimony)</option>
                </select>
              </div>
            </>
          )}

          <button className="btn btn-primary btn-full" onClick={submit} disabled={loading}>
            {loading ? <span className="spinner" /> : mode === "register" ? "Create account" : "Log in"}
          </button>
        </div>

        <p className="center muted" style={{ marginTop: "1rem" }}>
          {mode === "register" ? "Already have an account?" : "New here?"}{" "}
          <button
            className="btn-ghost"
            style={{ border: "none", background: "none", color: "var(--rose)", cursor: "pointer", fontWeight: 700 }}
            onClick={() => { setMode(mode === "register" ? "login" : "register"); setError(""); }}
          >
            {mode === "register" ? "Log in" : "Sign up"}
          </button>
        </p>
      </div>
    </div>
  );
}

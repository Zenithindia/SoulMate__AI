import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../api";

function initials(name) {
  return (name || "?").split(" ").map((w) => w[0]).join("").slice(0, 2).toUpperCase();
}

function Chat({ match, onBack }) {
  const [messages, setMessages] = useState([]);
  const [text, setText] = useState("");
  const [me, setMe] = useState(null);
  const logRef = useRef(null);

  const load = useCallback(async () => {
    const [msgs, profile] = await Promise.all([api.messages(match.match_id), api.me()]);
    setMe(profile.id);
    setMessages(msgs);
  }, [match.match_id]);

  useEffect(() => { load(); }, [load]);
  useEffect(() => { logRef.current?.scrollTo(0, logRef.current.scrollHeight); }, [messages]);

  async function send() {
    if (!text.trim()) return;
    const msg = await api.sendMessage(match.match_id, text.trim());
    setMessages((m) => [...m, msg]);
    setText("");
  }

  return (
    <div className="card">
      <div className="row" style={{ alignItems: "center", marginBottom: "0.8rem" }}>
        <button className="btn btn-ghost" style={{ flex: "0 0 auto", width: "auto" }} onClick={onBack}>← Back</button>
        <h3 style={{ flex: 1, textAlign: "center" }}>{match.other.display_name}</h3>
        <span className="muted" style={{ flex: "0 0 auto" }}>{match.compatibility}%</span>
      </div>
      <div className="chat-window">
        <div className="chat-log" ref={logRef}>
          {messages.length === 0 && <p className="muted center">Say hello 👋</p>}
          {messages.map((m) => (
            <div key={m.id} className={`bubble ${m.sender_id === me ? "mine" : "theirs"}`}>{m.body}</div>
          ))}
        </div>
        <div className="chat-input">
          <input
            value={text}
            onChange={(e) => setText(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && send()}
            placeholder="Type a message…"
          />
          <button className="btn btn-primary" onClick={send}>Send</button>
        </div>
      </div>
    </div>
  );
}

export default function Matches() {
  const [matches, setMatches] = useState([]);
  const [active, setActive] = useState(null);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    try { setMatches(await api.matches()); } finally { setLoading(false); }
  }, []);

  useEffect(() => { load(); }, [load]);

  if (active) return <div className="container"><Chat match={active} onBack={() => { setActive(null); load(); }} /></div>;
  if (loading) return <div className="empty"><span className="spinner" /></div>;

  return (
    <div className="container">
      <div className="card">
        <h2 style={{ marginBottom: "0.8rem" }}>Your matches</h2>
        {matches.length === 0 ? (
          <p className="muted center">No matches yet — keep swiping!</p>
        ) : (
          matches.map((m) => (
            <div className="match-row" key={m.match_id} onClick={() => setActive(m)}>
              <div className="avatar" style={{ backgroundImage: m.other.photos[0]
                ? `url(${api.mediaUrl(m.other.photos[0].url)})` : "none" }}>
                {!m.other.photos[0] && initials(m.other.display_name)}
              </div>
              <div style={{ flex: 1, minWidth: 0 }}>
                <strong>{m.other.display_name}, {m.other.age}</strong>
                <div className="muted" style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                  {m.last_message || "You matched! Start the conversation."}
                </div>
              </div>
              <span className="tag">{m.compatibility}%</span>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

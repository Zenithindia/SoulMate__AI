import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import CompatBars from "./CompatBars";

export default function SwipeDeck() {
  const [cards, setCards] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [toast, setToast] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setCards(await api.discovery(20));
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  async function act(action) {
    const card = cards[0];
    if (!card) return;
    setCards((c) => c.slice(1)); // optimistic pop
    try {
      const res = await api.swipe(card.profile.user_id, action);
      if (res.matched) {
        setToast(`💘 It's a match with ${card.profile.display_name}!`);
        setTimeout(() => setToast(""), 3500);
      }
    } catch (e) {
      setError(e.message);
    }
  }

  if (loading) return <div className="empty"><span className="spinner" /></div>;
  if (error) return <div className="container"><div className="alert alert-error">{error}</div></div>;

  const top = cards[0];

  return (
    <div className="container">
      {toast && <div className="alert alert-success">{toast}</div>}
      {!top ? (
        <div className="empty">
          <p>No more profiles right now.</p>
          <button className="btn btn-ghost" style={{ marginTop: "1rem" }} onClick={load}>Refresh</button>
        </div>
      ) : (
        <>
          <div className="deck">
            <div className="swipe-card">
              <div
                className="swipe-photo"
                style={{ backgroundImage: top.profile.photos[0]
                  ? `url(${api.mediaUrl(top.profile.photos[0].url)})` : "none" }}
              >
                <span className="score-pill">{top.compatibility}% match</span>
              </div>
              <div className="swipe-body">
                <div className="swipe-name">
                  {top.profile.display_name}, {top.profile.age}
                </div>
                <div className="muted">
                  {[top.profile.city, top.profile.profession].filter(Boolean).join(" · ")}
                  {top.distance_km != null && ` · ${top.distance_km} km away`}
                </div>
                {top.profile.bio && <p style={{ marginTop: "0.6rem" }}>{top.profile.bio}</p>}
                {top.profile.interests.length > 0 && (
                  <div className="tags">
                    {top.profile.interests.map((t) => <span className="tag" key={t}>{t}</span>)}
                  </div>
                )}
                <CompatBars breakdown={top.breakdown} />
              </div>
            </div>
          </div>

          <div className="deck-actions">
            <button className="circle-btn pass" onClick={() => act("pass")} title="Pass">✕</button>
            <button className="circle-btn super" onClick={() => act("superlike")} title="Super like">★</button>
            <button className="circle-btn like" onClick={() => act("like")} title="Like">♥</button>
          </div>
        </>
      )}
    </div>
  );
}

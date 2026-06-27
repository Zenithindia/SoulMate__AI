import { useState } from "react";
import "./theme.css";
import { auth } from "./api";
import AuthScreen from "./components/AuthScreen";
import SwipeDeck from "./components/SwipeDeck";
import Matches from "./components/Matches";
import Matrimony from "./components/Matrimony";
import ProfilePanel from "./components/ProfilePanel";

const TABS = [
  { id: "discover", label: "Discover", render: () => <SwipeDeck /> },
  { id: "matches", label: "Matches", render: () => <Matches /> },
  { id: "matrimony", label: "Matrimony", render: () => <Matrimony /> },
  { id: "profile", label: "Profile" },
];

export default function App() {
  const [loggedIn, setLoggedIn] = useState(auth.isLoggedIn());
  const [tab, setTab] = useState("discover");

  function logout() {
    auth.clear();
    setLoggedIn(false);
  }

  if (!loggedIn) {
    return <AuthScreen onAuthed={() => { setLoggedIn(true); setTab("discover"); }} />;
  }

  return (
    <div className="app-shell">
      <nav className="nav">
        <span className="nav-brand">♥ SoulMate AI</span>
        {TABS.map((t) => (
          <button
            key={t.id}
            className={`nav-tab ${tab === t.id ? "active" : ""}`}
            onClick={() => setTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </nav>

      {tab === "profile"
        ? <ProfilePanel onLogout={logout} />
        : TABS.find((t) => t.id === tab).render()}
    </div>
  );
}

import { useState } from "react";
import { api } from "../api";
import CompatBars from "./CompatBars";

const EMPTY = {
  gender: "", religion: "", community: "", mother_tongue: "",
  marital_status: "", education: "", diet: "", city: "",
  age_min: 18, age_max: 70,
};

export default function Matrimony() {
  const [filters, setFilters] = useState(EMPTY);
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const set = (k) => (e) => setFilters({ ...filters, [k]: e.target.value });

  async function search() {
    setLoading(true);
    setError("");
    try {
      setResults(await api.matrimonySearch(filters));
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="container">
      <div className="card">
        <h2 style={{ marginBottom: "0.8rem" }}>Matrimony search</h2>
        <div className="stack">
          <div className="row">
            <div>
              <label>Looking for</label>
              <select value={filters.gender} onChange={set("gender")}>
                <option value="">Any</option>
                <option value="female">Bride</option>
                <option value="male">Groom</option>
              </select>
            </div>
            <div>
              <label>Marital status</label>
              <select value={filters.marital_status} onChange={set("marital_status")}>
                <option value="">Any</option>
                <option value="never_married">Never married</option>
                <option value="divorced">Divorced</option>
                <option value="widowed">Widowed</option>
                <option value="separated">Separated</option>
              </select>
            </div>
          </div>
          <div className="row">
            <div><label>Religion</label><input value={filters.religion} onChange={set("religion")} placeholder="e.g. Hindu" /></div>
            <div><label>Community</label><input value={filters.community} onChange={set("community")} placeholder="e.g. Brahmin" /></div>
          </div>
          <div className="row">
            <div><label>Mother tongue</label><input value={filters.mother_tongue} onChange={set("mother_tongue")} placeholder="e.g. Hindi" /></div>
            <div><label>Diet</label>
              <select value={filters.diet} onChange={set("diet")}>
                <option value="">Any</option>
                <option value="veg">Vegetarian</option>
                <option value="non-veg">Non-vegetarian</option>
                <option value="vegan">Vegan</option>
                <option value="eggetarian">Eggetarian</option>
              </select>
            </div>
          </div>
          <div className="row">
            <div><label>Education</label><input value={filters.education} onChange={set("education")} placeholder="e.g. Engineer" /></div>
            <div><label>City</label><input value={filters.city} onChange={set("city")} placeholder="e.g. Pune" /></div>
          </div>
          <div className="row">
            <div><label>Age min</label><input type="number" value={filters.age_min} onChange={set("age_min")} /></div>
            <div><label>Age max</label><input type="number" value={filters.age_max} onChange={set("age_max")} /></div>
          </div>
          <button className="btn btn-primary btn-full" onClick={search} disabled={loading}>
            {loading ? <span className="spinner" /> : "Search"}
          </button>
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {results && (results.length === 0 ? (
        <div className="empty">No profiles matched your criteria.</div>
      ) : (
        results.map((c) => (
          <div className="card" key={c.profile.user_id}>
            <div className="row" style={{ alignItems: "center" }}>
              <div>
                <strong style={{ fontSize: "1.1rem" }}>{c.profile.display_name}, {c.profile.age}</strong>
                <div className="muted">
                  {[c.profile.religion, c.profile.community, c.profile.city].filter(Boolean).join(" · ")}
                </div>
                <div className="muted">
                  {[c.profile.education, c.profile.profession, c.profile.diet].filter(Boolean).join(" · ")}
                </div>
              </div>
              <span className="tag" style={{ flex: "0 0 auto" }}>{c.compatibility}% match</span>
            </div>
            {c.profile.bio && <p style={{ marginTop: "0.5rem" }}>{c.profile.bio}</p>}
            <CompatBars breakdown={c.breakdown} />
          </div>
        ))
      ))}
    </div>
  );
}

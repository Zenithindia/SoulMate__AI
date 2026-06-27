import { useEffect, useState } from "react";
import { api } from "../api";

export default function ProfilePanel({ onLogout }) {
  const [profile, setProfile] = useState(null);
  const [prefs, setPrefs] = useState({});
  const [saved, setSaved] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const [p, pr] = await Promise.all([api.getProfile(), api.getPreferences()]);
        setProfile({ ...p, interests: (p.interests || []).join(", ") });
        setPrefs(pr || {});
      } catch (e) { setError(e.message); }
    })();
  }, []);

  const setP = (k) => (e) => setProfile({ ...profile, [k]: e.target.value });
  const setPr = (k) => (e) => setPrefs({ ...prefs, [k]: e.target.value });

  async function save() {
    setError(""); setSaved("");
    try {
      const payload = {
        ...profile,
        interests: profile.interests
          ? profile.interests.split(",").map((s) => s.trim()).filter(Boolean) : [],
      };
      delete payload.user_id; delete payload.age; delete payload.gender; delete payload.photos;
      await api.updateProfile(payload);
      await api.setPreferences({
        age_min: numify(prefs.age_min), age_max: numify(prefs.age_max),
        religion: prefs.religion, community: prefs.community, diet: prefs.diet,
        education: prefs.education, location: prefs.location,
      });
      setSaved("Profile saved ✨");
      setTimeout(() => setSaved(""), 2500);
    } catch (e) { setError(e.message); }
  }

  async function upload(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      await api.uploadPhoto(file);
      const p = await api.getProfile();
      setProfile((cur) => ({ ...cur, photos: p.photos }));
    } catch (err) { setError(err.message); }
  }

  if (!profile) return <div className="empty"><span className="spinner" /></div>;

  return (
    <div className="container">
      <div className="card">
        <div className="row" style={{ alignItems: "center", marginBottom: "0.8rem" }}>
          <h2 style={{ flex: 1 }}>Your profile</h2>
          <button className="btn btn-ghost" style={{ flex: "0 0 auto", width: "auto" }} onClick={onLogout}>Log out</button>
        </div>

        {error && <div className="alert alert-error">{error}</div>}
        {saved && <div className="alert alert-success">{saved}</div>}

        <div className="tags" style={{ marginBottom: "0.8rem" }}>
          {(profile.photos || []).map((ph) => (
            <img key={ph.id} src={api.mediaUrl(ph.url)} alt="" width="72" height="72"
                 style={{ borderRadius: 12, objectFit: "cover" }} />
          ))}
          <label className="btn btn-ghost" style={{ width: "auto" }}>
            + Add photo
            <input type="file" accept="image/*" hidden onChange={upload} />
          </label>
        </div>

        <div className="stack">
          <div><label>Display name</label><input value={profile.display_name || ""} onChange={setP("display_name")} /></div>
          <div><label>Bio</label><textarea value={profile.bio || ""} onChange={setP("bio")} placeholder="Tell people about yourself…" /></div>
          <div className="row">
            <div><label>City</label><input value={profile.city || ""} onChange={setP("city")} /></div>
            <div><label>Height (cm)</label><input type="number" value={profile.height_cm || ""} onChange={setP("height_cm")} /></div>
          </div>
          <div><label>Interests (comma separated)</label><input value={profile.interests} onChange={setP("interests")} placeholder="hiking, cooking, music" /></div>

          <h3 style={{ marginTop: "0.5rem" }}>Matrimony details</h3>
          <div className="row">
            <div><label>Religion</label><input value={profile.religion || ""} onChange={setP("religion")} /></div>
            <div><label>Community</label><input value={profile.community || ""} onChange={setP("community")} /></div>
          </div>
          <div className="row">
            <div><label>Mother tongue</label><input value={profile.mother_tongue || ""} onChange={setP("mother_tongue")} /></div>
            <div><label>Marital status</label>
              <select value={profile.marital_status || ""} onChange={setP("marital_status")}>
                <option value="">—</option>
                <option value="never_married">Never married</option>
                <option value="divorced">Divorced</option>
                <option value="widowed">Widowed</option>
                <option value="separated">Separated</option>
              </select>
            </div>
          </div>
          <div className="row">
            <div><label>Education</label><input value={profile.education || ""} onChange={setP("education")} /></div>
            <div><label>Profession</label><input value={profile.profession || ""} onChange={setP("profession")} /></div>
          </div>
          <div className="row">
            <div><label>Diet</label>
              <select value={profile.diet || ""} onChange={setP("diet")}>
                <option value="">—</option>
                <option value="veg">Vegetarian</option>
                <option value="non-veg">Non-vegetarian</option>
                <option value="vegan">Vegan</option>
                <option value="eggetarian">Eggetarian</option>
              </select>
            </div>
            <div><label>Family type</label>
              <select value={profile.family_type || ""} onChange={setP("family_type")}>
                <option value="">—</option>
                <option value="nuclear">Nuclear</option>
                <option value="joint">Joint</option>
              </select>
            </div>
          </div>

          <h3 style={{ marginTop: "0.5rem" }}>Partner preferences</h3>
          <div className="row">
            <div><label>Age min</label><input type="number" value={prefs.age_min || ""} onChange={setPr("age_min")} /></div>
            <div><label>Age max</label><input type="number" value={prefs.age_max || ""} onChange={setPr("age_max")} /></div>
          </div>
          <div className="row">
            <div><label>Religion</label><input value={prefs.religion || ""} onChange={setPr("religion")} /></div>
            <div><label>Diet</label><input value={prefs.diet || ""} onChange={setPr("diet")} /></div>
          </div>

          <button className="btn btn-primary btn-full" onClick={save}>Save profile</button>
        </div>
      </div>
    </div>
  );
}

function numify(v) {
  if (v === "" || v == null) return null;
  const n = Number(v);
  return Number.isNaN(n) ? null : n;
}

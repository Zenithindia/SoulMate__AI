# SoulMate AI

A multi-user **dating + matrimony** platform combining two experiences in one
app:

- **Swipe-based dating** (Tinder-style): a ranked discovery feed, like / pass /
  super-like, mutual matching, and in-app chat.
- **Structured matrimony** (Jeevansaathi-style): rich marriage profiles
  (religion, community, mother tongue, education, diet, family, …), explicit
  partner preferences, and a filterable search.

Both are driven by a single **compatibility engine** that blends interest
overlap, partner-preference fit, personality traits (from an optional quiz),
proximity, and semantic bio similarity. Weights adapt to each user's mode.

## Repository layout

| Path                | What it is                                                        |
| ------------------- | ----------------------------------------------------------------- |
| `backend/`          | **Current** FastAPI platform — auth, profiles, swipe, match, chat, matrimony search, quiz. |
| `tests/`            | End-to-end API tests (`pytest`).                                  |
| `soulmate-frontend/`| React (CRA) single-page app for the platform.                     |
| `SoulMateAI-main/`  | **Legacy** prototype (Streamlit / single-user FastAPI / RNN level selector). Kept for reference; not used by the new platform. |

## Quick start

### Backend

```bash
cd backend
python3 -m pip install -r requirements.txt
cd ..
uvicorn backend.main:app --reload      # http://127.0.0.1:8000  (docs at /docs)
```

The API uses SQLite by default (`soulmate.db`, auto-created). Point
`DATABASE_URL` at Postgres for production. Configuration is environment-driven —
see `backend/config.py`.

### Frontend

```bash
cd soulmate-frontend
npm install
npm start                               # http://localhost:3000
```

Set `REACT_APP_API_URL` if the API is not at `http://127.0.0.1:8000/api`.

### Tests

```bash
python3 -m pytest tests/                # backend, end-to-end
cd soulmate-frontend && CI=true npm test -- --watchAll=false
```

## API overview

| Method & path                         | Purpose                              |
| ------------------------------------- | ------------------------------------ |
| `POST /api/auth/register`             | Create account + base profile        |
| `POST /api/auth/login-json`           | Log in (returns JWT)                  |
| `GET  /api/profiles/me`               | View own profile                     |
| `PUT  /api/profiles/me`               | Edit profile                         |
| `PUT  /api/profiles/me/preferences`   | Set matrimony partner preferences    |
| `POST /api/profiles/me/photos`        | Upload a photo (validated)           |
| `GET  /api/discovery`                 | Ranked swipe feed                    |
| `POST /api/swipe`                     | Like / pass / super-like             |
| `GET  /api/matches`                   | List mutual matches                  |
| `GET/POST /api/matches/{id}/messages` | Chat in a match                      |
| `GET  /api/matrimony/search`          | Filtered matrimony search            |
| `POST /api/quiz`                      | Submit compatibility quiz            |

## Compatibility engine

`backend/compatibility.py` produces a 0–100 score from:

- **interests** — Jaccard overlap of interest tags
- **preference** — how well a candidate satisfies stated partner criteria
- **personality** — trait complementarity from the quiz
- **proximity** — haversine distance vs. the viewer's max distance
- **semantic** — bio similarity (uses `sentence-transformers` if installed,
  otherwise a keyword-overlap fallback, so the platform runs with no ML deps)

Weights shift by `mode`: matrimony users weight explicit preferences highest;
dating users weight interests, semantics, and proximity.

## Notes on the rebuild

This platform replaces the original single-user prototype. Key changes:

- Real multi-user auth (JWT + bcrypt) and a relational schema, replacing the
  in-memory global session that only supported one user at a time.
- Committed user PII was removed from version control and `output/` is ignored.
- `requirements.txt` now matches what the code actually imports.
- The image "score" is no longer presented as a fabricated trained-model output.

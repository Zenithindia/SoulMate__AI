"""End-to-end API tests covering the full dating + matrimony flow.

Uses an isolated SQLite database per test session and FastAPI's TestClient,
so the suite runs without any external services or ML dependencies.
"""
from __future__ import annotations

import os
import tempfile

import pytest

# Point the app at a throwaway DB before importing it.
_TMP_DB = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP_DB}"
os.environ["UPLOAD_DIR"] = tempfile.mkdtemp()
os.environ["SECRET_KEY"] = "test-secret"

from fastapi.testclient import TestClient  # noqa: E402

from backend.database import init_db  # noqa: E402
from backend.main import app  # noqa: E402

init_db()
client = TestClient(app)


def _register(email, name, gender, dob="1995-01-01", mode="both"):
    r = client.post("/api/auth/register", json={
        "email": email, "password": "password123", "display_name": name,
        "gender": gender, "date_of_birth": dob, "mode": mode,
    })
    assert r.status_code == 201, r.text
    return r.json()["access_token"]


def _auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_register_and_login():
    _register("alice@example.com", "Alice", "female")
    # duplicate email rejected
    r = client.post("/api/auth/register", json={
        "email": "alice@example.com", "password": "password123",
        "display_name": "Alice2", "gender": "female", "date_of_birth": "1990-01-01",
    })
    assert r.status_code == 400
    # login works
    r = client.post("/api/auth/login-json", json={"email": "alice@example.com", "password": "password123"})
    assert r.status_code == 200 and "access_token" in r.json()
    # wrong password fails
    r = client.post("/api/auth/login-json", json={"email": "alice@example.com", "password": "nope"})
    assert r.status_code == 401


def test_auth_required():
    assert client.get("/api/profiles/me").status_code == 401


def test_profile_update_and_preferences():
    tok = _register("bob@example.com", "Bob", "male")
    r = client.put("/api/profiles/me", headers=_auth(tok), json={
        "bio": "I love hiking and cooking",
        "interests": ["hiking", "cooking", "travel"],
        "city": "Mumbai", "religion": "Hindu", "diet": "veg",
    })
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["interests"] == ["hiking", "cooking", "travel"]
    assert body["age"] >= 18

    r = client.put("/api/profiles/me/preferences", headers=_auth(tok), json={
        "age_min": 22, "age_max": 35, "religion": "Hindu", "diet": "veg",
    })
    assert r.status_code == 200
    assert r.json()["religion"] == "Hindu"


def test_swipe_creates_mutual_match_and_chat():
    m = _register("rahul@example.com", "Rahul", "male")
    f = _register("priya@example.com", "Priya", "female")
    m_id = client.get("/api/auth/me", headers=_auth(m)).json()["id"]
    f_id = client.get("/api/auth/me", headers=_auth(f)).json()["id"]

    # Rahul likes Priya -> no match yet.
    r = client.post("/api/swipe", headers=_auth(m), json={"target_id": f_id, "action": "like"})
    assert r.status_code == 200 and r.json()["matched"] is False

    # Priya likes Rahul -> mutual match.
    r = client.post("/api/swipe", headers=_auth(f), json={"target_id": m_id, "action": "like"})
    assert r.json()["matched"] is True
    match_id = r.json()["match_id"]

    # Both see the match.
    assert any(mt["match_id"] == match_id for mt in client.get("/api/matches", headers=_auth(m)).json())

    # They can chat.
    r = client.post(f"/api/matches/{match_id}/messages", headers=_auth(m), json={"body": "Hi Priya!"})
    assert r.status_code == 201
    msgs = client.get(f"/api/matches/{match_id}/messages", headers=_auth(f)).json()
    assert msgs[-1]["body"] == "Hi Priya!"


def test_cannot_swipe_self():
    tok = _register("self@example.com", "Self", "other")
    uid = client.get("/api/auth/me", headers=_auth(tok)).json()["id"]
    r = client.post("/api/swipe", headers=_auth(tok), json={"target_id": uid, "action": "like"})
    assert r.status_code == 400


def test_discovery_excludes_swiped_and_self():
    a = _register("dora@example.com", "Dora", "female", mode="dating")
    # Create a few male candidates Dora can see.
    for i in range(3):
        _register(f"male{i}@example.com", f"Male{i}", "male")
    feed = client.get("/api/discovery", headers=_auth(a)).json()
    ids = {c["profile"]["user_id"] for c in feed}
    a_id = client.get("/api/auth/me", headers=_auth(a)).json()["id"]
    assert a_id not in ids
    assert all(0 <= c["compatibility"] <= 100 for c in feed)

    if feed:
        target = feed[0]["profile"]["user_id"]
        client.post("/api/swipe", headers=_auth(a), json={"target_id": target, "action": "pass"})
        feed2 = client.get("/api/discovery", headers=_auth(a)).json()
        assert target not in {c["profile"]["user_id"] for c in feed2}


def test_matrimony_search_filters():
    tok = _register("seeker@example.com", "Seeker", "male", mode="matrimony")
    # Candidate matching the filter.
    cand = _register("meena@example.com", "Meena", "female")
    client.put("/api/profiles/me", headers=_auth(cand), json={
        "religion": "Hindu", "community": "Brahmin", "city": "Pune", "diet": "veg",
    })
    r = client.get("/api/matrimony/search", headers=_auth(tok),
                   params={"religion": "Hindu", "diet": "veg"})
    assert r.status_code == 200
    names = {c["profile"]["display_name"] for c in r.json()}
    assert "Meena" in names


def test_quiz_enriches_traits():
    tok = _register("quizzer@example.com", "Quizzer", "female")
    r = client.post("/api/quiz", headers=_auth(tok), json={"answers": {
        "q1": "I am an introvert who loves the outdoors",
        "q2": "I make decisions with my heart and value family deeply",
    }})
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["traits"]["introvert"] == 1
    assert 1 <= data["readiness_score"] <= 10

"""Compatibility scoring engine.

Produces a 0-100 blended compatibility score from several signals:

  * interests   — overlap of free-text interest tags (Jaccard).
  * preferences — how well a candidate satisfies the viewer's explicit
                  partner criteria (matrimony-style hard/soft filters).
  * personality — trait alignment derived from the optional quiz.
  * proximity   — geographic closeness (haversine).
  * semantic    — bio similarity. Uses sentence-transformers when installed,
                  otherwise falls back to keyword overlap so the platform runs
                  without heavy ML dependencies.

Weights adapt to the viewer's mode: matrimony users weight explicit
preferences far more heavily; dating users weight interests/semantics.
"""
from __future__ import annotations

import math
from datetime import date

from .models import Mode, PartnerPreference, Profile

# ---- optional semantic backend ------------------------------------------------ #
_EMBEDDER = None
_EMBED_TRIED = False


def _get_embedder():
    """Lazily load sentence-transformers; return None if unavailable."""
    global _EMBEDDER, _EMBED_TRIED
    if _EMBED_TRIED:
        return _EMBEDDER
    _EMBED_TRIED = True
    try:  # pragma: no cover - depends on optional heavy dependency
        from sentence_transformers import SentenceTransformer

        _EMBEDDER = SentenceTransformer("all-MiniLM-L6-v2")
    except Exception:
        _EMBEDDER = None
    return _EMBEDDER


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def calc_age(dob: date, on: date | None = None) -> int:
    on = on or date.today()
    return on.year - dob.year - ((on.month, on.day) < (dob.month, dob.day))


def _tags(raw: str | None) -> set[str]:
    if not raw:
        return set()
    return {t.strip().lower() for t in raw.split(",") if t.strip()}


def haversine_km(lat1, lon1, lat2, lon2) -> float | None:
    if None in (lat1, lon1, lat2, lon2):
        return None
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _semantic_similarity(text_a: str | None, text_b: str | None) -> float:
    a, b = (text_a or "").strip(), (text_b or "").strip()
    if not a or not b:
        return 0.0
    embedder = _get_embedder()
    if embedder is not None:  # pragma: no cover - exercised only when ML present
        import numpy as np

        va, vb = embedder.encode([a, b], normalize_embeddings=True)
        return max(0.0, float(np.dot(va, vb)))
    # Fallback: word-overlap cosine on bag of words.
    wa, wb = set(a.lower().split()), set(b.lower().split())
    return _jaccard(wa, wb)


def _preference_score(viewer_pref: PartnerPreference | None, cand: Profile) -> float:
    """How well the candidate matches the viewer's stated partner criteria (0-1)."""
    if viewer_pref is None:
        return 0.5  # neutral when no preferences set
    checks: list[float] = []
    cand_age = calc_age(cand.date_of_birth)

    if viewer_pref.age_min is not None and viewer_pref.age_max is not None:
        checks.append(1.0 if viewer_pref.age_min <= cand_age <= viewer_pref.age_max else 0.0)
    if viewer_pref.height_min_cm and viewer_pref.height_max_cm and cand.height_cm:
        checks.append(1.0 if viewer_pref.height_min_cm <= cand.height_cm <= viewer_pref.height_max_cm else 0.0)

    def _eq(pref_val, cand_val):
        if not pref_val:
            return None
        return 1.0 if (cand_val or "").lower() == pref_val.lower() else 0.0

    for c in (
        _eq(viewer_pref.religion, cand.religion),
        _eq(viewer_pref.community, cand.community),
        _eq(viewer_pref.mother_tongue, cand.mother_tongue),
        _eq(viewer_pref.diet, cand.diet),
        _eq(viewer_pref.education, cand.education),
    ):
        if c is not None:
            checks.append(c)

    if viewer_pref.marital_status and cand.marital_status:
        checks.append(1.0 if cand.marital_status.value == viewer_pref.marital_status else 0.0)
    if viewer_pref.location and cand.city:
        checks.append(1.0 if viewer_pref.location.lower() in cand.city.lower() else 0.0)

    return sum(checks) / len(checks) if checks else 0.5


def _personality_score(traits_a: dict[str, float], traits_b: dict[str, float]) -> float:
    """Trait complementarity (0-1). Ported & generalised from the original engine."""
    if not traits_a or not traits_b:
        return 0.5
    pairs = [
        ("introvert", "extrovert"),
        ("indoor", "outdoor"),
        ("emotional", "logical"),
    ]
    score, total = 0.0, 0
    for x, y in pairs:
        ax, ay = traits_a.get(x, 0), traits_a.get(y, 0)
        bx, by = traits_b.get(x, 0), traits_b.get(y, 0)
        if (ax and by) or (ay and bx):
            score += 1.0           # complementary
        elif (ax and bx) or (ay and by):
            score += 0.7           # similar
        else:
            score += 0.6
        total += 1
    # Shared-values dimensions reward similarity.
    for key in ("family", "traditional", "modern", "career"):
        if traits_a.get(key) and traits_b.get(key):
            score += 1.0
        else:
            score += 0.6
        total += 1
    return score / total if total else 0.5


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #
def score(
    viewer: Profile,
    viewer_pref: PartnerPreference | None,
    viewer_traits: dict[str, float],
    cand: Profile,
    cand_traits: dict[str, float],
    mode: Mode,
) -> tuple[int, dict[str, float], float | None]:
    """Return (0-100 score, component breakdown, distance_km)."""
    interests = _jaccard(_tags(viewer.interests), _tags(cand.interests))
    preference = _preference_score(viewer_pref, cand)
    personality = _personality_score(viewer_traits, cand_traits)
    semantic = _semantic_similarity(viewer.bio, cand.bio)
    dist = haversine_km(viewer.latitude, viewer.longitude, cand.latitude, cand.longitude)

    if dist is None:
        proximity = 0.5
    else:
        # Full marks within ~10km, decaying to 0 at the viewer's max distance.
        span = max(viewer.max_distance_km, 10)
        proximity = max(0.0, 1.0 - max(0.0, dist - 10) / span)

    if mode == Mode.matrimony:
        weights = {"preference": 0.45, "personality": 0.2, "semantic": 0.15,
                   "interests": 0.1, "proximity": 0.1}
    elif mode == Mode.dating:
        weights = {"interests": 0.3, "semantic": 0.25, "proximity": 0.25,
                   "personality": 0.15, "preference": 0.05}
    else:  # both
        weights = {"preference": 0.25, "interests": 0.2, "semantic": 0.2,
                   "personality": 0.2, "proximity": 0.15}

    components = {
        "interests": interests,
        "preference": preference,
        "personality": personality,
        "semantic": semantic,
        "proximity": proximity,
    }
    blended = sum(components[k] * w for k, w in weights.items())
    breakdown = {k: round(v * 100, 1) for k, v in components.items()}
    return int(round(blended * 100)), breakdown, (round(dist, 1) if dist is not None else None)


# --------------------------------------------------------------------------- #
# Quiz trait extraction (ported from the original prototype)
# --------------------------------------------------------------------------- #
def extract_traits(answers: dict[str, str]) -> dict[str, float]:
    traits = {k: 0.0 for k in (
        "introvert", "extrovert", "indoor", "outdoor", "emotional", "logical",
        "family", "career", "traditional", "modern",
    )}
    text = " ".join(answers.values()).lower()
    for key in ("introvert", "extrovert", "indoor", "outdoor", "family", "career"):
        if key in text:
            traits[key] += 1
    if any(w in text for w in ("feel", "emotion", "heart")):
        traits["emotional"] += 1
    if any(w in text for w in ("logic", "practical", "rational")):
        traits["logical"] += 1
    if any(w in text for w in ("traditional", "culture")):
        traits["traditional"] += 1
    if any(w in text for w in ("modern", "independent")):
        traits["modern"] += 1
    return traits


def readiness_score(answers: dict[str, str], traits: dict[str, float]) -> float:
    """Heuristic 1-10 relationship-readiness score from answer depth + balance."""
    if not answers:
        return 5.0
    avg_len = sum(len(a.split()) for a in answers.values()) / len(answers)
    depth = min(1.0, avg_len / 12)                     # richer answers → higher
    balance = min(1.0, sum(1 for v in traits.values() if v) / 6)
    return round(4 + depth * 4 + balance * 2, 1)

"""ORM -> response-schema helpers."""
from __future__ import annotations

import json

from .compatibility import calc_age
from .models import Profile, QuizResult
from .schemas import PhotoOut, ProfileOut


def profile_out(profile: Profile) -> ProfileOut:
    return ProfileOut(
        user_id=profile.user_id,
        display_name=profile.display_name,
        gender=profile.gender,
        age=calc_age(profile.date_of_birth),
        bio=profile.bio,
        city=profile.city,
        country=profile.country,
        height_cm=profile.height_cm,
        interests=[t.strip() for t in (profile.interests or "").split(",") if t.strip()],
        looking_for=profile.looking_for,
        religion=profile.religion,
        community=profile.community,
        mother_tongue=profile.mother_tongue,
        marital_status=profile.marital_status,
        education=profile.education,
        profession=profile.profession,
        annual_income=profile.annual_income,
        diet=profile.diet,
        smoking=profile.smoking,
        drinking=profile.drinking,
        family_type=profile.family_type,
        manglik=profile.manglik,
        photos=[PhotoOut.model_validate(p) for p in profile.user.photos],
    )


def traits_of(quiz: QuizResult | None) -> dict[str, float]:
    if quiz is None or not quiz.traits_json:
        return {}
    try:
        return json.loads(quiz.traits_json)
    except json.JSONDecodeError:
        return {}

"""Structured matrimony search — the Jeevansaathi-style filtered discovery.

Unlike the swipe feed, this lets users run explicit attribute filters
(religion, community, age, education, diet, location, …) and returns ranked,
non-anonymous matches with full profile detail.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import compatibility as compat
from ..database import get_db
from ..deps import get_current_user
from ..models import Gender, MaritalStatus, Profile, User
from ..schemas import Candidate
from ..serializers import profile_out, traits_of

router = APIRouter(prefix="/matrimony", tags=["matrimony"])


@router.get("/search", response_model=list[Candidate])
def search(
    gender: Gender | None = None,
    religion: str | None = None,
    community: str | None = None,
    mother_tongue: str | None = None,
    marital_status: MaritalStatus | None = None,
    education: str | None = None,
    diet: str | None = None,
    city: str | None = None,
    age_min: int = Query(default=18, ge=18, le=120),
    age_max: int = Query(default=70, ge=18, le=120),
    limit: int = Query(default=30, ge=1, le=100),
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = select(Profile).join(User, User.id == Profile.user_id).where(
        Profile.user_id != current.id,
        User.is_active.is_(True),
    )
    if gender is not None:
        q = q.where(Profile.gender == gender)
    elif current.profile.show_me is not None:
        q = q.where(Profile.gender == current.profile.show_me)
    if religion:
        q = q.where(Profile.religion.ilike(religion))
    if community:
        q = q.where(Profile.community.ilike(community))
    if mother_tongue:
        q = q.where(Profile.mother_tongue.ilike(mother_tongue))
    if marital_status is not None:
        q = q.where(Profile.marital_status == marital_status)
    if education:
        q = q.where(Profile.education.ilike(f"%{education}%"))
    if diet:
        q = q.where(Profile.diet.ilike(diet))
    if city:
        q = q.where(Profile.city.ilike(f"%{city}%"))

    my = current.profile
    my_traits = traits_of(current.quiz_result)
    results: list[tuple[int, Candidate]] = []
    for cand in db.scalars(q):
        age = compat.calc_age(cand.date_of_birth)
        if not (age_min <= age <= age_max):
            continue
        s, breakdown, dist = compat.score(
            my, current.preference, my_traits, cand, traits_of(cand.user.quiz_result), current.mode
        )
        results.append((s, Candidate(
            profile=profile_out(cand), compatibility=s, breakdown=breakdown, distance_km=dist
        )))

    results.sort(key=lambda t: t[0], reverse=True)
    return [c for _, c in results[:limit]]

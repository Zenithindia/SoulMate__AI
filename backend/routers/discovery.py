"""Discovery feed, swiping, and mutual matches — the swipe-dating core."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from .. import compatibility as compat
from ..config import settings
from ..database import get_db
from ..deps import get_current_user
from ..models import Gender, Match, Profile, Swipe, SwipeAction, User
from ..schemas import Candidate, MatchOut, SwipeRequest, SwipeResult
from ..serializers import profile_out, traits_of

router = APIRouter(tags=["discovery"])


def _ordered_pair(a: int, b: int) -> tuple[int, int]:
    return (a, b) if a < b else (b, a)


def _eligible_candidates(db: Session, me: User) -> list[Profile]:
    """All profiles the viewer hasn't swiped yet, filtered by gender + age window."""
    my = me.profile
    swiped = select(Swipe.target_id).where(Swipe.swiper_id == me.id)

    q = select(Profile).join(User, User.id == Profile.user_id).where(
        Profile.user_id != me.id,
        User.is_active.is_(True),
        Profile.user_id.notin_(swiped),
    )
    if my.show_me is not None:
        q = q.where(Profile.gender == my.show_me)
    candidates = list(db.scalars(q))

    # Age filtering is done in Python (DOB -> age) to stay DB-agnostic.
    out = []
    for c in candidates:
        age = compat.calc_age(c.date_of_birth)
        if my.age_min <= age <= my.age_max:
            out.append(c)
    return out


@router.get("/discovery", response_model=list[Candidate])
def discovery_feed(
    limit: int = Query(default=settings.DEFAULT_FEED_SIZE, ge=1, le=100),
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Ranked feed of candidates with compatibility scores."""
    my = current.profile
    my_traits = traits_of(current.quiz_result)
    scored: list[tuple[int, Candidate]] = []

    for cand in _eligible_candidates(db, current):
        s, breakdown, dist = compat.score(
            viewer=my,
            viewer_pref=current.preference,
            viewer_traits=my_traits,
            cand=cand,
            cand_traits=traits_of(cand.user.quiz_result),
            mode=current.mode,
        )
        if dist is not None and dist > my.max_distance_km:
            continue
        scored.append((s, Candidate(
            profile=profile_out(cand),
            compatibility=s,
            breakdown=breakdown,
            distance_km=dist,
        )))

    scored.sort(key=lambda t: t[0], reverse=True)
    return [c for _, c in scored[:limit]]


@router.post("/swipe", response_model=SwipeResult)
def swipe(
    payload: SwipeRequest,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.target_id == current.id:
        raise HTTPException(status_code=400, detail="You cannot swipe on yourself")
    target = db.get(User, payload.target_id)
    if target is None:
        raise HTTPException(status_code=404, detail="Target user not found")

    existing = db.scalar(
        select(Swipe).where(Swipe.swiper_id == current.id, Swipe.target_id == payload.target_id)
    )
    if existing:
        existing.action = payload.action
    else:
        db.add(Swipe(swiper_id=current.id, target_id=payload.target_id, action=payload.action))

    matched = False
    match_id = None
    if payload.action in (SwipeAction.like, SwipeAction.superlike):
        reciprocal = db.scalar(
            select(Swipe).where(
                Swipe.swiper_id == payload.target_id,
                Swipe.target_id == current.id,
                Swipe.action.in_([SwipeAction.like, SwipeAction.superlike]),
            )
        )
        if reciprocal:
            low, high = _ordered_pair(current.id, payload.target_id)
            match = db.scalar(
                select(Match).where(Match.user_low_id == low, Match.user_high_id == high)
            )
            if match is None:
                match = Match(user_low_id=low, user_high_id=high)
                db.add(match)
                db.flush()
            matched = True
            match_id = match.id

    db.commit()
    return SwipeResult(matched=matched, match_id=match_id)


@router.get("/matches", response_model=list[MatchOut])
def list_matches(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.scalars(
        select(Match).where(
            Match.is_active.is_(True),
            or_(Match.user_low_id == current.id, Match.user_high_id == current.id),
        )
    ).all()

    my = current.profile
    my_traits = traits_of(current.quiz_result)
    out: list[MatchOut] = []
    for m in rows:
        other_id = m.user_high_id if m.user_low_id == current.id else m.user_low_id
        other = db.query(Profile).filter_by(user_id=other_id).first()
        if other is None:
            continue
        s, _, _ = compat.score(
            my, current.preference, my_traits, other, traits_of(other.user.quiz_result), current.mode
        )
        last = m.messages[-1] if m.messages else None
        out.append(MatchOut(
            match_id=m.id,
            other=profile_out(other),
            compatibility=s,
            last_message=last.body if last else None,
            last_message_at=last.created_at if last else None,
            created_at=m.created_at,
        ))
    out.sort(key=lambda x: x.last_message_at or x.created_at, reverse=True)
    return out


@router.delete("/matches/{match_id}", status_code=204)
def unmatch(match_id: int, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    match = db.get(Match, match_id)
    if match is None or current.id not in (match.user_low_id, match.user_high_id):
        raise HTTPException(status_code=404, detail="Match not found")
    match.is_active = False
    db.commit()

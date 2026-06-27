"""Optional compatibility quiz.

Ported from the original adaptive questionnaire. The full RNN-driven level
selection is preserved in the legacy code under ``SoulMateAI-main/``; here we
keep a lightweight version that derives personality traits and a readiness
score used to enrich match compatibility.
"""
from __future__ import annotations

import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import compatibility as compat
from ..database import get_db
from ..deps import get_current_user
from ..models import QuizResult, User
from ..schemas import QuizOut, QuizSubmit

router = APIRouter(prefix="/quiz", tags=["quiz"])

# A compact, representative set of prompts (the legacy app loads 7 graded levels).
QUESTIONS: list[str] = [
    "Are you more of an introvert or an extrovert?",
    "Do you prefer spending time indoors or outdoors?",
    "Do you make decisions more with your heart (emotion) or head (logic)?",
    "What motivates you most in life right now?",
    "How important is family in your day-to-day decisions?",
    "Do you see yourself as more traditional or modern in relationships?",
    "How do you handle stress or conflict with a partner?",
]


@router.get("/questions")
def get_questions() -> dict[str, list[str]]:
    return {"questions": QUESTIONS}


@router.post("", response_model=QuizOut)
def submit_quiz(
    payload: QuizSubmit,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    traits = compat.extract_traits(payload.answers)
    readiness = compat.readiness_score(payload.answers, traits)
    summary = _summarise(traits, readiness)

    result = current.quiz_result or QuizResult(user_id=current.id)
    result.answers_json = json.dumps(payload.answers)
    result.traits_json = json.dumps(traits)
    result.readiness_score = readiness
    result.summary = summary
    if result.id is None:
        db.add(result)
    db.commit()
    return QuizOut(traits=traits, readiness_score=readiness, summary=summary)


def _summarise(traits: dict[str, float], readiness: float) -> str:
    leaning = []
    if traits.get("emotional") and not traits.get("logical"):
        leaning.append("emotionally driven")
    if traits.get("logical") and not traits.get("emotional"):
        leaning.append("logic-led")
    if traits.get("family"):
        leaning.append("family-oriented")
    if traits.get("modern"):
        leaning.append("modern-minded")
    if traits.get("traditional"):
        leaning.append("rooted in tradition")
    descriptor = ", ".join(leaning) if leaning else "balanced and adaptable"
    return (
        f"You come across as {descriptor}. Your relationship-readiness score is "
        f"{readiness}/10, suggesting you are {'well prepared' if readiness >= 7 else 'still exploring'} "
        f"for a meaningful connection."
    )

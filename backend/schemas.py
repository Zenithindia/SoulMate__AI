"""Pydantic v2 request/response schemas."""
from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .models import Gender, MaritalStatus, Mode, SwipeAction


# --------------------------------------------------------------------------- #
# Auth
# --------------------------------------------------------------------------- #
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    phone: str | None = None
    mode: Mode = Mode.both
    # Minimal profile captured at signup so the user is immediately discoverable.
    display_name: str = Field(min_length=1, max_length=80)
    gender: Gender
    date_of_birth: date


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    phone: str | None
    mode: Mode
    is_verified: bool
    created_at: datetime


# --------------------------------------------------------------------------- #
# Profile
# --------------------------------------------------------------------------- #
class ProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, max_length=80)
    bio: str | None = None
    city: str | None = None
    country: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    height_cm: int | None = Field(default=None, ge=100, le=250)
    interests: list[str] | None = None
    looking_for: str | None = None
    # Matrimony
    religion: str | None = None
    community: str | None = None
    mother_tongue: str | None = None
    marital_status: MaritalStatus | None = None
    education: str | None = None
    profession: str | None = None
    annual_income: int | None = Field(default=None, ge=0)
    diet: str | None = None
    smoking: str | None = None
    drinking: str | None = None
    family_type: str | None = None
    manglik: str | None = None
    # Discovery prefs
    show_me: Gender | None = None
    age_min: int | None = Field(default=None, ge=18, le=120)
    age_max: int | None = Field(default=None, ge=18, le=120)
    max_distance_km: int | None = Field(default=None, ge=1, le=20000)


class PhotoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    url: str
    is_primary: bool
    position: int


class ProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: int
    display_name: str
    gender: Gender
    age: int
    bio: str | None = None
    city: str | None = None
    country: str | None = None
    height_cm: int | None = None
    interests: list[str] = []
    looking_for: str | None = None
    religion: str | None = None
    community: str | None = None
    mother_tongue: str | None = None
    marital_status: MaritalStatus | None = None
    education: str | None = None
    profession: str | None = None
    annual_income: int | None = None
    diet: str | None = None
    smoking: str | None = None
    drinking: str | None = None
    family_type: str | None = None
    manglik: str | None = None
    photos: list[PhotoOut] = []


# --------------------------------------------------------------------------- #
# Partner preference (matrimony)
# --------------------------------------------------------------------------- #
class PartnerPreferenceIn(BaseModel):
    age_min: int | None = None
    age_max: int | None = None
    height_min_cm: int | None = None
    height_max_cm: int | None = None
    religion: str | None = None
    community: str | None = None
    mother_tongue: str | None = None
    marital_status: str | None = None
    education: str | None = None
    diet: str | None = None
    location: str | None = None


class PartnerPreferenceOut(PartnerPreferenceIn):
    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------------------------------- #
# Discovery / swipe / match
# --------------------------------------------------------------------------- #
class Candidate(BaseModel):
    """A profile surfaced in the discovery feed, with a compatibility breakdown."""
    profile: ProfileOut
    compatibility: int                 # 0-100 blended score
    breakdown: dict[str, float] = {}
    distance_km: float | None = None


class SwipeRequest(BaseModel):
    target_id: int
    action: SwipeAction


class SwipeResult(BaseModel):
    matched: bool
    match_id: int | None = None


class MatchOut(BaseModel):
    match_id: int
    other: ProfileOut
    compatibility: int
    last_message: str | None = None
    last_message_at: datetime | None = None
    created_at: datetime


# --------------------------------------------------------------------------- #
# Messaging
# --------------------------------------------------------------------------- #
class MessageCreate(BaseModel):
    body: str = Field(min_length=1, max_length=4000)


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    match_id: int
    sender_id: int
    body: str
    created_at: datetime
    read_at: datetime | None = None


# --------------------------------------------------------------------------- #
# Quiz
# --------------------------------------------------------------------------- #
class QuizSubmit(BaseModel):
    answers: dict[str, str]


class QuizOut(BaseModel):
    traits: dict[str, float]
    readiness_score: float
    summary: str

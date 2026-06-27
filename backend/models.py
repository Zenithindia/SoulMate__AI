"""SQLAlchemy ORM models.

The schema is intentionally dual-purpose:
  * "dating" fields (interests, bio, looking_for) power a Tinder-style swipe feed.
  * "matrimony" fields (religion, community, marital_status, partner preferences)
    power a Jeevansaathi-style structured search.
A single user can use either or both experiences (User.mode).
"""
from __future__ import annotations

import enum
from datetime import datetime, date

from sqlalchemy import (
    Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, String, Text,
    UniqueConstraint, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


# --------------------------------------------------------------------------- #
# Enums
# --------------------------------------------------------------------------- #
class Mode(str, enum.Enum):
    dating = "dating"
    matrimony = "matrimony"
    both = "both"


class Gender(str, enum.Enum):
    male = "male"
    female = "female"
    other = "other"


class SwipeAction(str, enum.Enum):
    like = "like"
    pass_ = "pass"
    superlike = "superlike"


class MaritalStatus(str, enum.Enum):
    never_married = "never_married"
    divorced = "divorced"
    widowed = "widowed"
    separated = "separated"


# --------------------------------------------------------------------------- #
# Core models
# --------------------------------------------------------------------------- #
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    phone: Mapped[str | None] = mapped_column(String(20), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    mode: Mapped[Mode] = mapped_column(Enum(Mode), default=Mode.both, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    profile: Mapped["Profile"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    preference: Mapped["PartnerPreference"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    photos: Mapped[list["Photo"]] = relationship(
        back_populates="user", cascade="all, delete-orphan", order_by="Photo.position"
    )
    quiz_result: Mapped["QuizResult"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )


class Profile(Base):
    __tablename__ = "profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)

    # --- Shared basics ---
    display_name: Mapped[str] = mapped_column(String(80), nullable=False)
    gender: Mapped[Gender] = mapped_column(Enum(Gender), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    bio: Mapped[str | None] = mapped_column(Text)
    city: Mapped[str | None] = mapped_column(String(120), index=True)
    country: Mapped[str | None] = mapped_column(String(120))
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    height_cm: Mapped[int | None] = mapped_column(Integer)

    # --- Dating ---
    interests: Mapped[str | None] = mapped_column(Text)        # comma-separated tags
    looking_for: Mapped[str | None] = mapped_column(String(60))  # e.g. "long-term", "casual"

    # --- Matrimony ---
    religion: Mapped[str | None] = mapped_column(String(60), index=True)
    community: Mapped[str | None] = mapped_column(String(80), index=True)  # caste / community
    mother_tongue: Mapped[str | None] = mapped_column(String(60))
    marital_status: Mapped[MaritalStatus | None] = mapped_column(Enum(MaritalStatus))
    education: Mapped[str | None] = mapped_column(String(120))
    profession: Mapped[str | None] = mapped_column(String(120))
    annual_income: Mapped[int | None] = mapped_column(Integer)  # in local currency units
    diet: Mapped[str | None] = mapped_column(String(40))        # veg / non-veg / vegan / eggetarian
    smoking: Mapped[str | None] = mapped_column(String(20))     # never / occasionally / regularly
    drinking: Mapped[str | None] = mapped_column(String(20))
    family_type: Mapped[str | None] = mapped_column(String(40)) # nuclear / joint
    manglik: Mapped[str | None] = mapped_column(String(20))     # yes / no / dont_know

    # --- Discovery preferences (who they want to see) ---
    show_me: Mapped[Gender | None] = mapped_column(Enum(Gender))
    age_min: Mapped[int] = mapped_column(Integer, default=18)
    age_max: Mapped[int] = mapped_column(Integer, default=60)
    max_distance_km: Mapped[int] = mapped_column(Integer, default=100)

    last_active: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    user: Mapped["User"] = relationship(back_populates="profile")


class PartnerPreference(Base):
    """Matrimony-style explicit partner criteria used for structured search & scoring."""
    __tablename__ = "partner_preferences"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)

    age_min: Mapped[int | None] = mapped_column(Integer)
    age_max: Mapped[int | None] = mapped_column(Integer)
    height_min_cm: Mapped[int | None] = mapped_column(Integer)
    height_max_cm: Mapped[int | None] = mapped_column(Integer)
    religion: Mapped[str | None] = mapped_column(String(60))
    community: Mapped[str | None] = mapped_column(String(80))
    mother_tongue: Mapped[str | None] = mapped_column(String(60))
    marital_status: Mapped[str | None] = mapped_column(String(40))
    education: Mapped[str | None] = mapped_column(String(120))
    diet: Mapped[str | None] = mapped_column(String(40))
    location: Mapped[str | None] = mapped_column(String(120))

    user: Mapped["User"] = relationship(back_populates="preference")


class Photo(Base):
    __tablename__ = "photos"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    position: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="photos")


class Swipe(Base):
    """A directional like/pass. A mutual like creates a Match."""
    __tablename__ = "swipes"
    __table_args__ = (UniqueConstraint("swiper_id", "target_id", name="uq_swipe_pair"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    swiper_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    target_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    action: Mapped[SwipeAction] = mapped_column(Enum(SwipeAction), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Match(Base):
    """A mutual connection. user_low_id < user_high_id keeps each pair unique."""
    __tablename__ = "matches"
    __table_args__ = (UniqueConstraint("user_low_id", "user_high_id", name="uq_match_pair"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_low_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    user_high_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    messages: Mapped[list["Message"]] = relationship(
        back_populates="match", cascade="all, delete-orphan", order_by="Message.created_at"
    )


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    match_id: Mapped[int] = mapped_column(ForeignKey("matches.id", ondelete="CASCADE"), index=True)
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    body: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    read_at: Mapped[datetime | None] = mapped_column(DateTime)

    match: Mapped["Match"] = relationship(back_populates="messages")


class QuizResult(Base):
    """Stores the adaptive compatibility-quiz output (ported from the original RNN flow)."""
    __tablename__ = "quiz_results"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    answers_json: Mapped[str] = mapped_column(Text, default="{}")
    traits_json: Mapped[str] = mapped_column(Text, default="{}")
    readiness_score: Mapped[float | None] = mapped_column(Float)
    summary: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="quiz_result")

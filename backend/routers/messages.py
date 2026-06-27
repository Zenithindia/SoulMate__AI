"""Chat between matched users."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import Match, Message, User
from ..schemas import MessageCreate, MessageOut

router = APIRouter(prefix="/matches/{match_id}/messages", tags=["messages"])


def _get_match_for_user(db: Session, match_id: int, user: User) -> Match:
    match = db.get(Match, match_id)
    if match is None or not match.is_active or user.id not in (match.user_low_id, match.user_high_id):
        raise HTTPException(status_code=404, detail="Match not found")
    return match


@router.get("", response_model=list[MessageOut])
def list_messages(
    match_id: int,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    match = _get_match_for_user(db, match_id, current)
    # Mark inbound messages as read.
    now = datetime.now(timezone.utc)
    for msg in match.messages:
        if msg.sender_id != current.id and msg.read_at is None:
            msg.read_at = now
    db.commit()
    return match.messages


@router.post("", response_model=MessageOut, status_code=201)
def send_message(
    match_id: int,
    payload: MessageCreate,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_match_for_user(db, match_id, current)
    msg = Message(match_id=match_id, sender_id=current.id, body=payload.body.strip())
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg

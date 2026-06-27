"""Profile viewing/editing, partner preferences, and photo upload."""
from __future__ import annotations

import os
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import get_current_user
from ..models import PartnerPreference, Photo, Profile, User
from ..schemas import (
    PartnerPreferenceIn, PartnerPreferenceOut, PhotoOut, ProfileOut, ProfileUpdate,
)
from ..serializers import profile_out

router = APIRouter(prefix="/profiles", tags=["profiles"])


def _require_profile(db: Session, user: User) -> Profile:
    if user.profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return user.profile


@router.get("/me", response_model=ProfileOut)
def get_my_profile(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return profile_out(_require_profile(db, current))


@router.put("/me", response_model=ProfileOut)
def update_my_profile(
    payload: ProfileUpdate,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _require_profile(db, current)
    data = payload.model_dump(exclude_unset=True)
    if "interests" in data and data["interests"] is not None:
        data["interests"] = ",".join(data.pop("interests"))
    for field, value in data.items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile_out(profile)


@router.get("/{user_id}", response_model=ProfileOut)
def get_profile(user_id: int, _: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter_by(user_id=user_id).first()
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile_out(profile)


# ---------------- Partner preferences (matrimony) ---------------- #
@router.put("/me/preferences", response_model=PartnerPreferenceOut)
def set_preferences(
    payload: PartnerPreferenceIn,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pref = current.preference
    if pref is None:
        pref = PartnerPreference(user_id=current.id)
        db.add(pref)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(pref, field, value)
    db.commit()
    db.refresh(pref)
    return pref


@router.get("/me/preferences", response_model=PartnerPreferenceOut)
def get_preferences(current: User = Depends(get_current_user)):
    if current.preference is None:
        return PartnerPreferenceOut()
    return current.preference


# ---------------- Photos ---------------- #
@router.post("/me/photos", response_model=PhotoOut, status_code=status.HTTP_201_CREATED)
async def upload_photo(
    file: UploadFile = File(...),
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=415, detail="Only JPEG, PNG or WebP images are allowed")

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Empty file")
    if len(contents) > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds maximum size")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    ext = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}[file.content_type]
    fname = f"{current.id}_{uuid.uuid4().hex}{ext}"
    path = os.path.join(settings.UPLOAD_DIR, fname)
    with open(path, "wb") as fh:
        fh.write(contents)

    is_first = len(current.photos) == 0
    photo = Photo(
        user_id=current.id,
        url=f"/media/{fname}",
        is_primary=is_first,
        position=len(current.photos),
    )
    db.add(photo)
    db.commit()
    db.refresh(photo)
    return photo


@router.delete("/me/photos/{photo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_photo(photo_id: int, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    photo = db.get(Photo, photo_id)
    if photo is None or photo.user_id != current.id:
        raise HTTPException(status_code=404, detail="Photo not found")
    db.delete(photo)
    db.commit()

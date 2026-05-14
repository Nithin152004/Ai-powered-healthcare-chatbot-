from pydantic import BaseModel, Field

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User

router = APIRouter(tags=["profile"])


class ProfileUpdate(BaseModel):
    full_name: str | None = None
    preferred_language: str | None = Field(default=None, max_length=16)


@router.get("/profile")
def read_profile(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "preferred_language": user.preferred_language,
        "is_admin": user.is_admin,
    }


@router.patch("/profile")
def update_profile(
    body: ProfileUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if body.full_name:
        user.full_name = body.full_name
    if body.preferred_language:
        user.preferred_language = body.preferred_language
    db.add(user)
    db.commit()
    db.refresh(user)
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "preferred_language": user.preferred_language,
    }

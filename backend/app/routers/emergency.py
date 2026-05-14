from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.crypto import encrypt_text
from app.database import get_db
from app.deps import get_optional_user
from app.models import EmergencyAlert, User
from app.schemas import EmergencyCheckRequest
from app.services.emergency import detect_emergency

router = APIRouter(tags=["emergency"])


@router.post("/emergency-check")
def emergency_check(
    body: EmergencyCheckRequest,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    result = detect_emergency(body.text)
    if result.get("is_emergency") and user:
        reason = result["matches"][0]["reason"] if result.get("matches") else "emergency"
        alert = EmergencyAlert(
            user_id=user.id,
            reason=reason,
            snippet_encrypted=encrypt_text(body.text[:500]),
        )
        db.add(alert)
        db.commit()
    return result

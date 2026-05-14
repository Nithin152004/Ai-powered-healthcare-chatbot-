import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.crypto import decrypt_text
from app.database import get_db
from app.deps import get_current_user
from app.models import ChatMessage, ChatSession, PredictionRecord, User

router = APIRouter(tags=["history"])


@router.get("/history")
def history(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user.id)
        .order_by(ChatSession.updated_at.desc())
        .limit(50)
        .all()
    )
    out: list[dict] = []
    for s in sessions:
        msgs = (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == s.id)
            .order_by(ChatMessage.created_at.asc())
            .all()
        )
        out.append(
            {
                "id": s.id,
                "title": s.title,
                "updated_at": s.updated_at,
                "messages": [
                    {
                        "id": m.id,
                        "role": m.role,
                        "content": decrypt_text(m.content_encrypted),
                        "created_at": m.created_at,
                    }
                    for m in msgs
                ],
            }
        )
    return {"sessions": out}


@router.get("/predictions/history")
def prediction_history(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = (
        db.query(PredictionRecord)
        .filter(PredictionRecord.user_id == user.id)
        .order_by(PredictionRecord.created_at.desc())
        .limit(100)
        .all()
    )
    return [
        {
            "id": r.id,
            "created_at": r.created_at,
            "input": json.loads(r.input_features_json),
            "results": json.loads(r.results_json),
        }
        for r in rows
    ]

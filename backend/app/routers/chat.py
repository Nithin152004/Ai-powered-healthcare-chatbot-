import json
from datetime import datetime, timezone
from typing import Iterator

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.deps import get_current_user
from app.models import ChatMessage, ChatSession, User
from app.schemas import ChatRequest
from app.services.chat_ai import compose_guidance, iter_openai_reply, offline_reply
from app.services.symptom_nlp import analyze_symptoms_payload

router = APIRouter(tags=["chat"])


def _sse(data: dict) -> str:
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/chat")
def chat(
    body: ChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    emergency = compose_guidance(body.message)
    ctx = json.dumps(
        {
            "symptoms": emergency["symptoms"],
            "predictions": emergency["top_predictions"],
            "emergency": emergency["emergency"],
        },
        ensure_ascii=False,
    )

    session = None
    if body.session_id:
        session = (
            db.query(ChatSession)
            .filter(ChatSession.id == body.session_id, ChatSession.user_id == user.id)
            .first()
        )
    if not session:
        session = ChatSession(user_id=user.id, title=body.message[:80])
        db.add(session)
        db.commit()
        db.refresh(session)

    user_msg = ChatMessage(
        session_id=session.id,
        role="user",
        content_encrypted=encrypt_text(body.message),
        metadata_json=json.dumps({"language": body.language or user.preferred_language}),
    )
    db.add(user_msg)
    session.updated_at = datetime.now(timezone.utc)
    db.add(session)
    db.commit()

    settings_openai = bool(get_settings().openai_api_key)

    if body.stream and settings_openai:

        def event_stream() -> Iterator[str]:
            yield _sse({"type": "session", "session_id": session.id})
            full = []
            for chunk in iter_openai_reply(body.message, ctx):
                full.append(chunk)
                yield _sse({"type": "token", "content": chunk})
            assistant_text = "".join(full)
            am = ChatMessage(
                session_id=session.id,
                role="assistant",
                content_encrypted=encrypt_text(assistant_text),
                metadata_json=json.dumps({"emergency": emergency["emergency"]}),
            )
            db.add(am)
            session.updated_at = datetime.now(timezone.utc)
            db.add(session)
            db.commit()
            yield _sse({"type": "done"})

        return StreamingResponse(event_stream(), media_type="text/event-stream")

    text = offline_reply(body.message, ctx, emergency)
    am = ChatMessage(
        session_id=session.id,
        role="assistant",
        content_encrypted=encrypt_text(text),
        metadata_json=json.dumps({"emergency": emergency["emergency"]}),
    )
    db.add(am)
    session.updated_at = datetime.now(timezone.utc)
    db.add(session)
    db.commit()
    return {
        "session_id": session.id,
        "reply": text,
        "emergency": emergency["emergency_payload"],
        "analysis": analyze_symptoms_payload(body.message),
        "health_score": emergency["health_score"],
    }

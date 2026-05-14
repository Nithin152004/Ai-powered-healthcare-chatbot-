import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.crypto import encrypt_text
from app.database import get_db
from app.deps import get_current_user
from app.models import SymptomEntry, User
from app.schemas import AnalyzeSymptomsRequest
from app.services.emergency import detect_emergency
from app.services.ml_service import get_predictor
from app.services.symptom_nlp import analyze_symptoms_payload, extract_symptoms_from_text, health_score

router = APIRouter(tags=["analyze"])


@router.post("/analyze-symptoms")
def analyze_symptoms(
    body: AnalyzeSymptomsRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    analysis = analyze_symptoms_payload(body.text)
    emergency = detect_emergency(body.text)
    symptoms = extract_symptoms_from_text(body.text)
    predictor = get_predictor()
    ml = predictor.predict(symptoms) if predictor.is_ready() else {"consensus_top": []}
    entry = SymptomEntry(
        user_id=user.id,
        raw_text_encrypted=encrypt_text(body.text),
        structured_symptoms_json=json.dumps(symptoms, ensure_ascii=False),
        severity=analysis["severity"],
    )
    db.add(entry)
    db.commit()
    return {
        **analysis,
        "emergency": emergency,
        "predictions": ml,
        "health_score": health_score(symptoms, bool(emergency.get("is_emergency"))),
    }

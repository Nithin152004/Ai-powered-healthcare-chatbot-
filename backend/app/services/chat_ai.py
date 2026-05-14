from typing import Iterator, List

from openai import OpenAI

from app.config import get_settings
from app.schemas import DISCLAIMER
from app.services.emergency import detect_emergency
from app.services.ml_service import get_predictor
from app.services.symptom_nlp import extract_symptoms_from_text, health_score


SYSTEM_PROMPT = f"""You are MediAI Nexus, an empathetic healthcare triage assistant.
Rules:
- Never give a definitive diagnosis or prescribe medications.
- Always encourage professional care when symptoms are serious or uncertain.
- Be calm, concise, and medically safe.
- End responses with this disclaimer on its own line: {DISCLAIMER}
- If the user describes emergency symptoms, tell them to seek emergency services immediately.
"""


def iter_openai_reply(user_message: str, context: str) -> Iterator[str]:
    settings = get_settings()
    if not settings.openai_api_key:
        return
    client = OpenAI(api_key=settings.openai_api_key)
    stream = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT + "\nContext:\n" + context},
            {"role": "user", "content": user_message},
        ],
        stream=True,
        temperature=0.4,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content or ""
        if delta:
            yield delta


def offline_reply(user_message: str, context: str, guidance: dict) -> str:
    lines: List[str] = []
    lines.append("Thank you for sharing how you are feeling. I am here to help you think through next steps safely.")
    if guidance.get("emergency"):
        lines.append(
            "**Possible emergency:** please contact local emergency services or go to the nearest emergency department now."
        )
    preds = guidance.get("top_predictions") or []
    if preds:
        lines.append(
            "Based on the pattern of symptoms you described, some **non-definitive possibilities** to discuss with a clinician include:"
        )
        for p in preds[:3]:
            lines.append(f"- {p['disease']} (model confidence ~{int(p['confidence']*100)}%)")
    lines.append("**Self-care (general):** rest, hydrate with water or oral rehydration if tolerated, and monitor symptoms.")
    lines.append("**When to seek care soon:** worsening fever, new rash, breathing difficulty, confusion, or severe pain.")
    lines.append(f"**Health score (informational only):** {guidance.get('health_score', 'n/a')}/100")
    lines.append("")
    lines.append(DISCLAIMER)
    return "\n\n".join(lines)


def compose_guidance(user_message: str) -> dict:
    emergency = detect_emergency(user_message)
    symptoms = extract_symptoms_from_text(user_message)
    predictor = get_predictor()
    ml = predictor.predict(symptoms) if predictor.is_ready() else {"consensus_top": []}
    top = ml.get("consensus_top", []) if isinstance(ml, dict) else []
    return {
        "emergency": bool(emergency.get("is_emergency")),
        "emergency_payload": emergency,
        "symptoms": symptoms,
        "top_predictions": top,
        "health_score": health_score(symptoms, bool(emergency.get("is_emergency"))),
        "precautions": [
            "Track temperature and fluid intake.",
            "Avoid strenuous activity until symptoms improve.",
            "Use OTC medicines only as directed on the label and if appropriate for you; ask a pharmacist if unsure.",
        ],
    }

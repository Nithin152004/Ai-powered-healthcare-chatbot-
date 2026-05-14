import json
import re
from pathlib import Path
from typing import Any


def _metadata_path() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "ml" / "models" / "metadata.json"
        if cand.exists():
            return cand
    return Path.cwd() / "ml" / "models" / "metadata.json"


def _load_feature_columns() -> list[str]:
    meta_path = _metadata_path()
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        return list(meta.get("feature_columns", []))
    return []


def extract_symptoms_from_text(text: str) -> dict[str, int]:
    cols = _load_feature_columns()
    text_l = text.lower()
    found: dict[str, int] = {}
    for col in cols:
        human = col.replace("_", " ")
        if human in text_l or col.replace("_", "") in text_l.replace(" ", ""):
            found[col] = 1
            continue
        pattern = r"\b" + re.escape(human) + r"\b"
        if re.search(pattern, text_l):
            found[col] = 1
    return found


FOLLOWUPS = [
    "How long have these symptoms lasted?",
    "Do you have body aches or chills?",
    "Any cough, sore throat, or runny nose?",
    "Any difficulty breathing, chest tightness, or dizziness?",
    "Have you measured your temperature, and do you have rash or eye pain?",
]


def suggest_followups(existing: dict[str, int]) -> list[str]:
    return FOLLOWUPS[:4]


def severity_from_symptoms(symptoms: dict[str, int], text: str) -> str:
    score = sum(symptoms.values())
    if re.search(r"\b(severe|worst|can't breathe|faint)\b", text, re.I):
        return "high"
    if score >= 5:
        return "moderate"
    if score >= 2:
        return "mild"
    return "low"


def analyze_symptoms_payload(text: str) -> dict[str, Any]:
    symptoms = extract_symptoms_from_text(text)
    severity = severity_from_symptoms(symptoms, text)
    return {
        "extracted_symptoms": symptoms,
        "severity": severity,
        "follow_up_questions": suggest_followups(symptoms),
        "disclaimer": (
            "This chatbot provides preliminary guidance and is not a replacement for professional medical consultation."
        ),
    }


def health_score(symptoms: dict[str, int], emergency: bool) -> int:
    if emergency:
        return max(20, 40 - len(symptoms) * 3)
    base = 92
    base -= len(symptoms) * 6
    return max(35, min(100, base))

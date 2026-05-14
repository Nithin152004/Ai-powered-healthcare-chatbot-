import re
from dataclasses import dataclass
from typing import List


@dataclass
class EmergencyMatch:
    level: str
    reason: str
    keywords: List[str]


EMERGENCY_RULES: list[tuple[str, re.Pattern[str], str]] = [
    (
        "critical",
        re.compile(
            r"\b(chest\s*pain|crushing\s*pain|heart\s*attack|cardiac\s*arrest)\b",
            re.I,
        ),
        "Possible cardiac emergency — seek emergency care immediately (call local emergency services).",
    ),
    (
        "critical",
        re.compile(
            r"\b(severe\s*shortness\s*of\s*breath|cannot\s*breathe|choking|gasping|blue\s*lips)\b",
            re.I,
        ),
        "Severe breathing difficulty — treat as a medical emergency.",
    ),
    (
        "critical",
        re.compile(
            r"\b(stroke|facial\s*drooping|slurred\s*speech|sudden\s*weakness\s*on\s*one\s*side|sudden\s*confusion)\b",
            re.I,
        ),
        "Possible stroke symptoms — seek emergency care immediately.",
    ),
    (
        "high",
        re.compile(r"\b(unconscious|fainted|non[- ]responsive|seizure)\b", re.I),
        "Altered consciousness or seizure — urgent medical evaluation needed.",
    ),
    (
        "high",
        re.compile(r"\b(severe\s*bleeding|hemorrhage|coughing\s*blood)\b", re.I),
        "Severe bleeding — seek urgent care or emergency services.",
    ),
]


def detect_emergency(text: str) -> dict:
    hits: list[EmergencyMatch] = []
    for level, pattern, reason in EMERGENCY_RULES:
        m = pattern.search(text)
        if m:
            hits.append(EmergencyMatch(level=level, reason=reason, keywords=[m.group(0)]))
    if not hits:
        return {"is_emergency": False, "matches": []}
    critical = [h for h in hits if h.level == "critical"]
    chosen = critical or hits
    return {
        "is_emergency": True,
        "highest_level": "critical" if critical else "high",
        "matches": [
            {"level": h.level, "reason": h.reason, "keywords": h.keywords} for h in chosen
        ],
        "user_message": (
            "We detected possible emergency symptoms. Please call your local emergency number "
            "or go to the nearest emergency department now. This assistant cannot diagnose or treat emergencies."
        ),
    }

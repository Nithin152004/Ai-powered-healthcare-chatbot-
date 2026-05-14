import json
from collections import Counter
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_admin
from app.models import ChatSession, EmergencyAlert, PredictionRecord, User

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
def admin_stats(db: Session = Depends(get_db), _admin: User = Depends(get_current_admin)):
    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)
    preds = db.query(PredictionRecord).filter(PredictionRecord.created_at >= week_ago).all()
    diseases: Counter[str] = Counter()
    for p in preds:
        try:
            data = json.loads(p.results_json)
            for item in data.get("consensus_top", [])[:1]:
                diseases[item.get("disease", "unknown")] += 1
        except Exception:
            continue
    top = [{"disease": k, "count": v} for k, v in diseases.most_common(10)]
    return {
        "total_users": db.query(func.count(User.id)).scalar() or 0,
        "total_chats": db.query(func.count(ChatSession.id)).scalar() or 0,
        "total_predictions": db.query(func.count(PredictionRecord.id)).scalar() or 0,
        "total_emergency_alerts": db.query(func.count(EmergencyAlert.id)).scalar() or 0,
        "predictions_last_7_days": len(preds),
        "top_predicted_conditions": top,
    }

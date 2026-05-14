import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import PredictionRecord, User
from app.schemas import PredictRequest
from app.services.ml_service import get_predictor

router = APIRouter(tags=["predict"])


@router.post("/predict")
def predict(payload: PredictRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    predictor = get_predictor()
    result = predictor.predict(payload.symptoms)
    rec = PredictionRecord(
        user_id=user.id,
        input_features_json=json.dumps(payload.symptoms, ensure_ascii=False),
        results_json=json.dumps(result, ensure_ascii=False),
    )
    db.add(rec)
    db.commit()
    return result

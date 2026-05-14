import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np


def _resolve_models_dir() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "ml" / "models"
        if cand.exists():
            return cand
    return Path.cwd() / "ml" / "models"


class MLPredictor:
    def __init__(self) -> None:
        self.models_dir = _resolve_models_dir()
        self._feature_cols: list[str] | None = None
        self._label_classes: list[str] | None = None
        self._label_encoder: Any = None
        self._models: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        meta_path = self.models_dir / "metadata.json"
        if not meta_path.exists():
            return
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        self._feature_cols = meta.get("feature_columns", [])
        self._label_classes = meta.get("label_classes", [])
        le_path = self.models_dir / "label_encoder.joblib"
        if le_path.exists():
            self._label_encoder = joblib.load(le_path)
        for name in ("random_forest", "xgboost", "logistic_regression"):
            p = self.models_dir / f"{name}.joblib"
            if p.exists():
                self._models[name] = joblib.load(p)

    def is_ready(self) -> bool:
        return bool(self._feature_cols and self._label_classes and self._models)

    def vectorize(self, symptoms: dict[str, int]) -> np.ndarray:
        if not self._feature_cols:
            return np.array([])
        vec = np.zeros((1, len(self._feature_cols)), dtype=np.float32)
        for i, col in enumerate(self._feature_cols):
            vec[0, i] = float(symptoms.get(col, 0))
        return vec

    def predict(self, symptoms: dict[str, int]) -> dict[str, Any]:
        if not self.is_ready():
            return {
                "ready": False,
                "message": "ML models not trained yet. Run ml/train_models.py",
                "predictions": [],
            }
        x = self.vectorize(symptoms)
        per_model: list[dict[str, Any]] = []
        aggregate: dict[str, float] = {}
        for name, model in self._models.items():
            if not hasattr(model, "predict_proba"):
                continue
            proba = model.predict_proba(x)[0]
            top_idx = np.argsort(proba)[::-1][:5]
            class_ids = np.asarray(model.classes_)
            preds = []
            for idx in top_idx:
                cid = int(class_ids[int(idx)])
                if self._label_encoder is not None:
                    disease = str(self._label_encoder.inverse_transform([cid])[0])
                elif self._label_classes and cid < len(self._label_classes):
                    disease = str(self._label_classes[cid])
                else:
                    disease = str(cid)
                score = float(proba[int(idx)])
                preds.append({"disease": disease, "confidence": round(score, 4)})
                aggregate[disease] = aggregate.get(disease, 0.0) + score
            per_model.append({"model": name, "top": preds})
        merged = sorted(
            [{"disease": k, "confidence": round(v / max(len(self._models), 1), 4)} for k, v in aggregate.items()],
            key=lambda x: x["confidence"],
            reverse=True,
        )[:5]
        return {"ready": True, "per_model": per_model, "consensus_top": merged}


_predictor: MLPredictor | None = None


def get_predictor() -> MLPredictor:
    global _predictor
    if _predictor is None:
        _predictor = MLPredictor()
    return _predictor

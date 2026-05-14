"""
Train Random Forest, XGBoost, and Logistic Regression classifiers on symptom data.
Outputs joblib models, metadata, accuracy plots, and confusion matrices under ml/.
Run from repository root: python ml/train_models.py
"""

from __future__ import annotations

import json
import random
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "datasets" / "symptom_training.csv"
MODEL_DIR = ROOT / "ml" / "models"
ARTIFACT_DIR = ROOT / "ml" / "artifacts"


SYMPTOMS = [
    "fever",
    "headache",
    "body_ache",
    "cough",
    "sore_throat",
    "runny_nose",
    "fatigue",
    "chills",
    "nausea",
    "vomiting",
    "diarrhea",
    "rash",
    "joint_pain",
    "abdominal_pain",
    "shortness_of_breath",
    "chest_tightness",
    "dizziness",
    "loss_of_appetite",
    "dehydration",
    "eye_pain",
    "swollen_lymph_nodes",
    "night_sweats",
    "muscle_weakness",
    "confusion",
    "bleeding_gums",
]

DISEASES = [
    "Common Cold",
    "Influenza",
    "Viral Fever",
    "COVID-19 Likelihood",
    "Dengue Possibility",
    "Gastroenteritis",
    "Migraine",
    "Allergic Rhinitis",
    "Streptococcal Sore Throat (possible)",
    "Bronchitis",
    "Anemia Related Fatigue",
    "Urinary Tract Infection",
]


def disease_profile(disease: str) -> dict[str, float]:
    rng = np.random.default_rng(abs(hash(disease)) % (2**32))
    base = {s: 0.0 for s in SYMPTOMS}
    patterns: dict[str, dict[str, float]] = {
        "Common Cold": {"runny_nose": 0.9, "sore_throat": 0.7, "cough": 0.6, "fatigue": 0.5},
        "Influenza": {"fever": 0.9, "body_ache": 0.85, "fatigue": 0.9, "chills": 0.7, "headache": 0.6},
        "Viral Fever": {"fever": 0.95, "fatigue": 0.7, "headache": 0.55, "chills": 0.5},
        "COVID-19 Likelihood": {"fever": 0.7, "cough": 0.75, "fatigue": 0.8, "shortness_of_breath": 0.45},
        "Dengue Possibility": {"fever": 0.95, "body_ache": 0.9, "rash": 0.5, "eye_pain": 0.35},
        "Gastroenteritis": {"nausea": 0.85, "vomiting": 0.7, "diarrhea": 0.9, "abdominal_pain": 0.6},
        "Migraine": {"headache": 0.95, "nausea": 0.5, "dizziness": 0.45, "eye_pain": 0.3},
        "Allergic Rhinitis": {"runny_nose": 0.85, "sore_throat": 0.4, "fatigue": 0.35},
        "Streptococcal Sore Throat (possible)": {"sore_throat": 0.95, "fever": 0.65, "swollen_lymph_nodes": 0.55},
        "Bronchitis": {"cough": 0.9, "chest_tightness": 0.55, "fatigue": 0.6},
        "Anemia Related Fatigue": {"fatigue": 0.95, "dizziness": 0.55, "shortness_of_breath": 0.35},
        "Urinary Tract Infection": {"abdominal_pain": 0.55, "fever": 0.45, "fatigue": 0.5, "confusion": 0.15},
    }
    for s, p in patterns.get(disease, {"fever": 0.4, "fatigue": 0.5}).items():
        base[s] = p
    noise = rng.normal(0, 0.08, len(SYMPTOMS))
    for i, s in enumerate(SYMPTOMS):
        v = base[s] + noise[i]
        base[s] = float(np.clip(v, 0, 1))
    return base


def ensure_dataset(rows_per_class: int = 120) -> pd.DataFrame:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH)
    rows = []
    for disease in DISEASES:
        for _ in range(rows_per_class):
            prof = disease_profile(disease)
            row = {s: int(random.random() < prof[s]) for s in SYMPTOMS}
            row["prognosis"] = disease
            rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(DATA_PATH, index=False)
    return df


def plot_confusion(cm: np.ndarray, labels: list[str], title: str, out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 8))
    im = ax.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
    ax.figure.colorbar(im, ax=ax)
    ax.set(
        xticks=np.arange(cm.shape[1]),
        yticks=np.arange(cm.shape[0]),
        xticklabels=labels,
        yticklabels=labels,
        ylabel="True label",
        xlabel="Predicted label",
        title=title,
    )
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main() -> None:
    df = ensure_dataset()
    X = df[SYMPTOMS].values
    y = df["prognosis"].values
    le = LabelEncoder()
    y_enc = le.fit_transform(y)
    X_train, X_test, _, y_test, y_train_enc, y_test_enc = train_test_split(
        X, y, y_enc, test_size=0.2, random_state=42, stratify=y_enc
    )

    models = {
        "random_forest": RandomForestClassifier(n_estimators=200, random_state=42),
        "xgboost": XGBClassifier(
            n_estimators=250,
            max_depth=6,
            learning_rate=0.05,
            subsample=0.9,
            colsample_bytree=0.9,
            random_state=42,
            eval_metric="mlogloss",
        ),
        "logistic_regression": LogisticRegression(max_iter=500),
    }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    classes = [str(c) for c in le.classes_]
    metadata = {"feature_columns": SYMPTOMS, "label_classes": classes}
    (MODEL_DIR / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    joblib.dump(le, MODEL_DIR / "label_encoder.joblib")

    metrics: dict[str, dict] = {}
    for name, model in models.items():
        model.fit(X_train, y_train_enc)
        preds_enc = model.predict(X_test)
        preds = le.inverse_transform(np.asarray(preds_enc, dtype=int))
        acc = accuracy_score(y_test, preds)
        metrics[name] = {"accuracy": float(acc)}
        print(name, "accuracy", acc)
        print(classification_report(y_test, preds))
        cm = confusion_matrix(y_test, preds, labels=classes)
        plot_confusion(cm, classes, f"Confusion matrix — {name}", ARTIFACT_DIR / f"confusion_{name}.png")
        joblib.dump(model, MODEL_DIR / f"{name}.joblib")

    # Accuracy bar chart
    names = list(metrics.keys())
    accs = [metrics[n]["accuracy"] for n in names]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(names, accs, color=["#2563eb", "#10b981", "#f97316"])
    ax.set_ylim(0, 1)
    ax.set_ylabel("Accuracy")
    ax.set_title("Model accuracy (hold-out test)")
    fig.tight_layout()
    fig.savefig(ARTIFACT_DIR / "accuracy_comparison.png", dpi=150)
    plt.close(fig)

    (ARTIFACT_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print("Saved models to", MODEL_DIR)


if __name__ == "__main__":
    main()
    # Extension: plug in TensorFlow/PyTorch embeddings as extra columns before `main()`
    # or train a neural head on top of frozen representations for multimodal triage.

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "random_forest.pkl"
METRICS_PATH = ROOT / "models" / "metrics.json"


class StudentInput(BaseModel):
    attendance_rate: float = Field(..., ge=0, le=100)
    study_hours_per_week: float = Field(..., ge=0, le=40)
    assignments_score: float = Field(..., ge=0, le=100)
    class_participation: float = Field(..., ge=1, le=10)
    gpa: float = Field(..., ge=0, le=1.0)
    quiz_average: float = Field(..., ge=0, le=100)


class PredictionResponse(BaseModel):
    predicted_score: float
    predicted_cgpa: float
    performance_category: str
    risk_level: str
    model: str


def _cors_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


app = FastAPI(
    title="Student Performance Predictor API",
    description="Inference-only API backed by an offline-trained Random Forest model.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model_bundle: dict[str, Any] | None = None


@app.on_event("startup")
def load_model() -> None:
    global model_bundle
    if not MODEL_PATH.exists():
        raise RuntimeError("Model file not found. Run `python training/train_model.py` first.")
    model_bundle = joblib.load(MODEL_PATH)


def score_to_category(score: float) -> str:
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "On Track"
    return "Needs Support"


def score_to_risk(score: float) -> str:
    if score >= 85:
        return "Low"
    if score >= 70:
        return "Moderate"
    return "High"


def category_to_risk(category: str) -> str:
    return {
        "Excellent": "Low",
        "On Track": "Moderate",
        "Needs Support": "High",
    }.get(category, "Moderate")


def clamp_score_to_category(score: float, category: str) -> float:
    bands = {
        "Needs Support": (45.0, 69.4),
        "On Track": (70.0, 84.4),
        "Excellent": (85.0, 98.0),
    }
    low, high = bands.get(category, (0.0, 100.0))
    return max(low, min(high, score))


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "Student Performance Predictor API", "status": "ready"}


@app.get("/health")
def health() -> dict[str, str | bool]:
    return {
        "status": "ok",
        "model_loaded": model_bundle is not None,
        "model_file": str(MODEL_PATH.name),
    }


@app.get("/metrics")
def metrics() -> dict[str, Any]:
    if not METRICS_PATH.exists():
        raise HTTPException(status_code=404, detail="Metrics file not found.")
    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))


@app.post("/predict", response_model=PredictionResponse)
def predict(payload: StudentInput) -> PredictionResponse:
    if model_bundle is None:
        raise HTTPException(status_code=503, detail="Model is not loaded.")

    feature_names = model_bundle["feature_names"]
    model = model_bundle["model"]
    payload_data = payload.model_dump() if hasattr(payload, "model_dump") else payload.dict()
    row = pd.DataFrame([payload_data], columns=feature_names)
    performance_category = str(model.predict(row)[0])

    score_anchors = model_bundle.get("score_anchors", {})
    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(row)[0]
        predicted_score = sum(
            float(probability) * float(score_anchors.get(class_name, 78.0))
            for class_name, probability in zip(model.classes_, probabilities)
        )
    else:
        predicted_score = float(score_anchors.get(performance_category, 78.0))

    predicted_score = clamp_score_to_category(predicted_score, performance_category)

    return PredictionResponse(
        predicted_score=round(predicted_score, 1),
        predicted_cgpa=round(predicted_score / 10, 2),
        performance_category=performance_category,
        risk_level=category_to_risk(performance_category),
        model=model_bundle.get("model_name", "Random Forest"),
    )

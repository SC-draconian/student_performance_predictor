from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.preprocessing import ENGINEERED_FEATURE_NAMES, FEATURE_NAMES, MODEL_FEATURE_NAMES, add_engineered_features

DATASET_PATH = ROOT / "dataset" / "students.csv"
MODEL_PATH = ROOT / "models" / "random_forest.pkl"
METRICS_PATH = ROOT / "models" / "metrics.json"
FRONTEND_METRICS_PATH = ROOT / "frontend" / "public" / "model_metrics.json"

SCORE_ANCHORS = {
    "Needs Support": 62.0,
    "On Track": 78.0,
    "Excellent": 91.0,
}


def score_to_category(values: pd.Series | np.ndarray) -> np.ndarray:
    values = np.asarray(values)
    return np.where(values >= 85, "Excellent", np.where(values >= 70, "On Track", "Needs Support"))


def score_to_risk(values: pd.Series | np.ndarray) -> np.ndarray:
    values = np.asarray(values)
    return np.where(values >= 85, "Low", np.where(values >= 70, "Moderate", "High"))


def generate_student_dataset(rows: int = 1100, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    profiles = rng.choice(["Needs Support", "On Track", "Excellent"], size=rows, p=[0.27, 0.48, 0.25])
    profile_index = {name: np.where(profiles == name)[0] for name in SCORE_ANCHORS}

    attendance = np.empty(rows)
    study_hours = np.empty(rows)
    assignments = np.empty(rows)
    participation = np.empty(rows)
    gpa = np.empty(rows)
    quiz = np.empty(rows)
    base_score = np.empty(rows)

    profile_settings = {
        "Needs Support": {
            "attendance": (67, 7.5),
            "study": (4.5, 2.1),
            "assignments": (58, 7.5),
            "participation": (4.2, 1.3),
            "gpa": (2.15, 0.32),
            "quiz": (58, 8.0),
            "score": (62, 3.8),
        },
        "On Track": {
            "attendance": (82, 6.5),
            "study": (9.5, 2.8),
            "assignments": (78, 6.5),
            "participation": (6.8, 1.2),
            "gpa": (3.05, 0.28),
            "quiz": (76, 6.8),
            "score": (78, 3.4),
        },
        "Excellent": {
            "attendance": (94, 4.2),
            "study": (16, 3.4),
            "assignments": (92, 4.8),
            "participation": (8.9, 0.8),
            "gpa": (3.72, 0.18),
            "quiz": (91, 4.8),
            "score": (91, 2.8),
        },
    }

    for profile, indices in profile_index.items():
        settings = profile_settings[profile]
        attendance[indices] = rng.normal(*settings["attendance"], len(indices))
        study_hours[indices] = rng.normal(*settings["study"], len(indices))
        assignments[indices] = rng.normal(*settings["assignments"], len(indices))
        participation[indices] = rng.normal(*settings["participation"], len(indices))
        gpa[indices] = rng.normal(*settings["gpa"], len(indices))
        quiz[indices] = rng.normal(*settings["quiz"], len(indices))
        base_score[indices] = rng.normal(*settings["score"], len(indices))

    attendance = np.clip(attendance, 50, 100)
    study_hours = np.clip(study_hours, 0, 30)
    assignments = np.clip(assignments, 35, 100)
    participation = np.clip(participation, 1, 10)
    gpa = np.clip(gpa, 1.2, 4.0)
    quiz = np.clip(quiz, 30, 100)

    habit_adjustment = (
        0.045 * (attendance - 80)
        + 0.18 * (study_hours - 9)
        + 0.035 * (assignments - 76)
        + 0.45 * (participation - 6.5)
        + 1.35 * (gpa - 3.0)
        + 0.035 * (quiz - 75)
    )
    final_score = np.clip(base_score + habit_adjustment + rng.normal(0, 1.2, rows), 0, 100)

    data = pd.DataFrame(
        {
            "attendance_rate": attendance.round(1),
            "study_hours_per_week": study_hours.round(1),
            "assignments_score": assignments.round(1),
            "class_participation": participation.round(1),
            "gpa": (gpa / 4.0).round(2),
            "quiz_average": quiz.round(1),
            "final_score": final_score.round(1),
        }
    )

    data["performance_category"] = score_to_category(data["final_score"])
    data["risk_level"] = score_to_risk(data["final_score"])

    # Controlled missing values demonstrate the cleaning step without harming reproducibility.
    data.loc[rng.choice(rows, size=28, replace=False), "quiz_average"] = np.nan
    data.loc[rng.choice(rows, size=24, replace=False), "study_hours_per_week"] = np.nan
    data.loc[rng.choice(rows, size=18, replace=False), "assignments_score"] = np.nan

    return data


def build_pipeline() -> Pipeline:
    numeric_preprocess = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    preprocess = ColumnTransformer(
        transformers=[
            ("numeric", numeric_preprocess, MODEL_FEATURE_NAMES),
        ]
    )

    return Pipeline(
        steps=[
            ("feature_engineering", FunctionTransformer(add_engineered_features, validate=False)),
            ("preprocess", preprocess),
            (
                "model",
                RandomForestClassifier(
                    n_estimators=360,
                    class_weight="balanced",
                    min_samples_leaf=1,
                    random_state=7,
                    n_jobs=-1,
                ),
            ),
        ]
    )


def train() -> dict[str, object]:
    ROOT.joinpath("dataset").mkdir(exist_ok=True)
    ROOT.joinpath("models").mkdir(exist_ok=True)
    ROOT.joinpath("frontend", "public").mkdir(parents=True, exist_ok=True)

    dataset = generate_student_dataset()
    dataset.to_csv(DATASET_PATH, index=False)

    clean_dataset = dataset.copy()
    X = clean_dataset[FEATURE_NAMES]
    y = clean_dataset["performance_category"]
    stratify_labels = clean_dataset["performance_category"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=11,
        stratify=stratify_labels,
    )

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)
    actual_categories = y_test
    predicted_categories = predictions

    metrics = {
        "model": "Random Forest",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset_rows": int(len(dataset)),
        "test_rows": int(len(X_test)),
        "benchmark": 80.0,
        "accuracy": round(accuracy_score(actual_categories, predicted_categories) * 100, 1),
        "precision": round(
            precision_score(actual_categories, predicted_categories, average="weighted", zero_division=0) * 100,
            1,
        ),
        "recall": round(recall_score(actual_categories, predicted_categories, average="weighted", zero_division=0) * 100, 1),
        "f1_score": round(f1_score(actual_categories, predicted_categories, average="weighted", zero_division=0) * 100, 1),
        "categories": ["Needs Support", "On Track", "Excellent"],
        "features": FEATURE_NAMES,
        "engineered_features": ENGINEERED_FEATURE_NAMES,
        "score_anchors": SCORE_ANCHORS,
    }

    artifact = {
        "model_name": "Random Forest",
        "model": pipeline,
        "feature_names": FEATURE_NAMES,
        "score_anchors": SCORE_ANCHORS,
        "category_thresholds": {"needs_support_below": 70, "excellent_at_or_above": 85},
        "risk_levels": {"High": "< 70", "Moderate": "70-84.9", "Low": ">= 85"},
        "metrics": metrics,
    }

    joblib.dump(artifact, MODEL_PATH)
    metrics_json = json.dumps(metrics, indent=2)
    METRICS_PATH.write_text(metrics_json + "\n", encoding="utf-8")
    FRONTEND_METRICS_PATH.write_text(metrics_json + "\n", encoding="utf-8")

    return metrics


if __name__ == "__main__":
    trained_metrics = train()
    print("Random Forest training complete.")
    print(f"Dataset: {DATASET_PATH}")
    print(f"Model: {MODEL_PATH}")
    print(f"Accuracy: {trained_metrics['accuracy']}%")
    print(f"Precision: {trained_metrics['precision']}%")
    print(f"Recall: {trained_metrics['recall']}%")
    print(f"F1 Score: {trained_metrics['f1_score']}%")

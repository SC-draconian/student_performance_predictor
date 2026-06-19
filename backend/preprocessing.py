from __future__ import annotations

import pandas as pd


FEATURE_NAMES = [
    "attendance_rate",
    "study_hours_per_week",
    "assignments_score",
    "class_participation",
    "gpa",
    "quiz_average",
]

ENGINEERED_FEATURE_NAMES = [
    "assessment_average",
    "study_attendance_index",
    "engagement_index",
]

MODEL_FEATURE_NAMES = FEATURE_NAMES + ENGINEERED_FEATURE_NAMES


def add_engineered_features(data):
    frame = pd.DataFrame(data, columns=FEATURE_NAMES).copy()
    for column in FEATURE_NAMES:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    frame["assessment_average"] = frame[["assignments_score", "quiz_average"]].mean(axis=1)
    frame["study_attendance_index"] = frame["study_hours_per_week"] * (frame["attendance_rate"] / 100)
    frame["engagement_index"] = (frame["class_participation"] * 10 + frame["attendance_rate"]) / 2

    return frame[MODEL_FEATURE_NAMES]


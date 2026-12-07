"""Predict dropout risk for a single student."""

from pathlib import Path

import joblib
import pandas as pd


MODEL_PATH = (
    Path(__file__).resolve().parents[1] / "models" / "linear_regression_model.joblib"
)


def predict_risk(student_features: dict) -> float:
    """Use the saved training pipeline and return a score between 0 and 1."""
    model = joblib.load(MODEL_PATH)
    student = pd.DataFrame([student_features])
    score = float(model.predict(student)[0])
    return min(1.0, max(0.0, score))

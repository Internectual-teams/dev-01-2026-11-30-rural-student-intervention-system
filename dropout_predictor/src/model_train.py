"""Train and evaluate regression models on preprocessed student data."""

from math import sqrt
from pathlib import Path

import joblib
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


RIDGE_MODEL_PATH = (
    Path(__file__).resolve().parents[1] / "models" / "ridge_regression_model.joblib"
)


def regression_metrics(y_test, predictions) -> dict[str, float]:
    """Calculate test errors and R² for a regression model."""
    if len(y_test) < 2:
        raise ValueError("R² requires at least two students in the test set.")
    return {
        "MAE": float(mean_absolute_error(y_test, predictions)),
        "RMSE": sqrt(mean_squared_error(y_test, predictions)),
        "R2": float(r2_score(y_test, predictions)),
    }


def train_and_evaluate_ridge(X_train, X_test, y_train, y_test) -> dict[str, float]:
    """Fit Ridge on the prepared training features, evaluate, and save it."""
    model = Ridge(alpha=1.0)
    model.fit(X_train, y_train)
    metrics = regression_metrics(y_test, model.predict(X_test))

    RIDGE_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, RIDGE_MODEL_PATH)
    return metrics

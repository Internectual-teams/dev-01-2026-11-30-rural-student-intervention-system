"""Train and evaluate a linear model for student dropout risk."""

import argparse
from math import sqrt
from pathlib import Path

import joblib
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline

from .data_prep import StudentPreprocessor, load_data_splits
from .predict import MODEL_PATH


def train_and_evaluate(file_path: str | Path) -> dict[str, float]:
    """Train on the preprocessed training split, score the test split, and save."""
    X_train, X_test, y_train, y_test = load_data_splits(file_path)
    if len(y_test) < 2:
        raise ValueError("R² requires at least two students in the test set.")

    model = Pipeline(
        [("preprocess", StudentPreprocessor()), ("regression", LinearRegression())]
    )
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    metrics = {
        "MAE": float(mean_absolute_error(y_test, predictions)),
        "RMSE": sqrt(mean_squared_error(y_test, predictions)),
        "R2": float(r2_score(y_test, predictions)),
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "file_path",
        nargs="?",
        type=Path,
        default=Path("cleaned_student_data.json"),
        help="path to the cleaned student JSON (default: cleaned_student_data.json)",
    )
    args = parser.parse_args()

    metrics = train_and_evaluate(args.file_path)
    for name, value in metrics.items():
        print(f"{name}: {value:.6f}")
    print(f"Model saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()

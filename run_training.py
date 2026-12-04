"""Compare Linear and Ridge regression on the same student data split."""

import argparse
from pathlib import Path

from sklearn.linear_model import LinearRegression

from dropout_predictor.src.data_prep import load_and_preprocess_data
from dropout_predictor.src.model_train import (
    RIDGE_MODEL_PATH,
    regression_metrics,
    train_and_evaluate_ridge,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "file_path",
        nargs="?",
        type=Path,
        default=Path("dropout_predictor/data/cleaned_student_data.json"),
        help="path to the cleaned student JSON",
    )
    args = parser.parse_args()

    X_train, X_test, y_train, y_test = load_and_preprocess_data(args.file_path)
    baseline = LinearRegression().fit(X_train, y_train)
    linear_metrics = regression_metrics(y_test, baseline.predict(X_test))
    ridge_metrics = train_and_evaluate_ridge(X_train, X_test, y_train, y_test)

    results = {"Linear Regression": linear_metrics, "Ridge Regression": ridge_metrics}
    print(f"{'Model':<20} {'MAE':>10} {'RMSE':>10} {'R2':>10}")
    for name, metrics in results.items():
        print(
            f"{name:<20} {metrics['MAE']:10.6f} "
            f"{metrics['RMSE']:10.6f} {metrics['R2']:10.6f}"
        )

    # Ridge won on the synthetic test split by R² (0.8268 vs. 0.8236 for Linear).
    if linear_metrics["R2"] == ridge_metrics["R2"]:
        print("Both models have the same test R2.")
    else:
        better_model = max(results, key=lambda name: results[name]["R2"])
        print(f"{better_model} performed better by test R2.")
    print(f"Ridge model saved to {RIDGE_MODEL_PATH}")


if __name__ == "__main__":
    main()

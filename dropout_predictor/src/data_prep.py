"""Prepare student records for dropout-risk regression."""

from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder


TARGET_COLUMN = "dropout_risk_score"
CATEGORICAL_COLUMNS = ("village_code", "household_income_group")


def load_and_preprocess_data(
    file_path: str | Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """Return an 80/20 split with preprocessing learned from the training rows."""
    data = pd.read_json(
        file_path,
        dtype=dict.fromkeys(CATEGORICAL_COLUMNS, "string"),
        convert_dates=False,
    )
    if TARGET_COLUMN not in data:
        raise ValueError(f"Missing required target column: {TARGET_COLUMN}")

    y = pd.to_numeric(data[TARGET_COLUMN], errors="coerce")
    if y.isna().any() or y.isin([float("inf"), float("-inf")]).any():
        raise ValueError(f"{TARGET_COLUMN} must contain a finite number for every student.")

    X = data.drop(columns=TARGET_COLUMN)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    numeric_columns = X_train.select_dtypes(include="number").columns
    categorical_columns = X_train.columns.difference(numeric_columns, sort=False)

    train_numeric = X_train[numeric_columns]
    # A column with no observed training values has no median.
    medians = train_numeric.median().fillna(0)
    train_numeric = train_numeric.fillna(medians)
    test_numeric = X_test[numeric_columns].fillna(medians)

    if categorical_columns.empty:
        return train_numeric, test_numeric, y_train, y_test

    train_categories = X_train[categorical_columns].astype("string")
    test_categories = X_test[categorical_columns].astype("string")
    for column in categorical_columns:
        modes = train_categories[column].mode()
        fill_value = modes.iloc[0] if not modes.empty else "<missing>"
        train_categories[column] = train_categories[column].fillna(fill_value)
        test_categories[column] = test_categories[column].fillna(fill_value)

    encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    train_encoded = encoder.fit_transform(train_categories)
    test_encoded = encoder.transform(test_categories)
    encoded_columns = encoder.get_feature_names_out()

    train_indicators = pd.DataFrame(
        train_encoded, index=X_train.index, columns=encoded_columns
    )
    test_indicators = pd.DataFrame(
        test_encoded, index=X_test.index, columns=encoded_columns
    )
    X_train = pd.concat([train_numeric, train_indicators], axis=1)
    X_test = pd.concat([test_numeric, test_indicators], axis=1)
    return X_train, X_test, y_train, y_test

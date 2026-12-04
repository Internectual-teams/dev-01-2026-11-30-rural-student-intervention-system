"""Prepare student records for dropout-risk regression."""

from pathlib import Path

import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.utils.validation import check_is_fitted


TARGET_COLUMN = "dropout_risk_score"
CATEGORICAL_COLUMNS = ("village_code", "household_income_group")


def load_data_splits(
    file_path: str | Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """Load student records and split them before fitting preprocessing."""
    data = pd.read_json(
        file_path,
        dtype=dict.fromkeys(CATEGORICAL_COLUMNS, "object"),
        convert_dates=False,
    )
    if TARGET_COLUMN not in data:
        raise ValueError(f"Missing required target column: {TARGET_COLUMN}")

    y = pd.to_numeric(data[TARGET_COLUMN], errors="coerce")
    if y.isna().any() or y.isin([float("inf"), float("-inf")]).any():
        raise ValueError(f"{TARGET_COLUMN} must contain a finite number for every student.")

    return train_test_split(
        data.drop(columns=TARGET_COLUMN), y, test_size=0.2, random_state=42
    )


def _category_label(value: object) -> str:
    # Pandas can represent integer codes as floats when the column has nulls.
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


class StudentPreprocessor(TransformerMixin, BaseEstimator):
    """Learn imputation values and one-hot categories from the training rows."""

    def fit(self, X: pd.DataFrame, y=None):
        self.numeric_columns_ = X.select_dtypes(include="number").columns.drop(
            list(CATEGORICAL_COLUMNS), errors="ignore"
        )
        self.categorical_columns_ = X.columns.difference(
            self.numeric_columns_, sort=False
        )
        # A completely missing numeric column has no training median.
        self.medians_ = X[self.numeric_columns_].median().fillna(0)
        self.encoder_ = None
        if not self.categorical_columns_.empty:
            categories = self._categories(X)
            self.modes_ = {}
            for column in self.categorical_columns_:
                modes = categories[column].mode()
                self.modes_[column] = modes.iloc[0] if not modes.empty else "<missing>"
            self.encoder_ = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
            self.encoder_.fit(categories.fillna(self.modes_))
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        check_is_fitted(self, "encoder_")
        numeric = X.reindex(columns=self.numeric_columns_)
        numeric = numeric.apply(pd.to_numeric, errors="coerce").fillna(self.medians_)
        if self.encoder_ is None:
            return numeric

        categories = self._categories(X).fillna(self.modes_)
        indicators = pd.DataFrame(
            self.encoder_.transform(categories),
            index=X.index,
            columns=self.encoder_.get_feature_names_out(),
        )
        return pd.concat([numeric, indicators], axis=1)

    def _categories(self, X: pd.DataFrame) -> pd.DataFrame:
        return X.reindex(columns=self.categorical_columns_).apply(
            lambda column: column.map(_category_label, na_action="ignore").astype("string")
        )


def load_and_preprocess_data(
    file_path: str | Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """Return an 80/20 split with preprocessing learned from the training rows."""
    X_train, X_test, y_train, y_test = load_data_splits(file_path)
    preprocessor = StudentPreprocessor()
    return (
        preprocessor.fit_transform(X_train),
        preprocessor.transform(X_test),
        y_train,
        y_test,
    )

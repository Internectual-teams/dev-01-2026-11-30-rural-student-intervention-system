"""Data export module for Gram Shiksha Seva Rural Student Intervention System."""

from __future__ import annotations

from pathlib import Path
from typing import Union

import pandas as pd

DEFAULT_CLEANED_JSON_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "cleaned_student_data.json"
)


def export_cleaned_data_json(
    df: pd.DataFrame,
    output_path: Union[str, Path] = DEFAULT_CLEANED_JSON_PATH,
) -> Path:
    """Export a cleaned student DataFrame to a JSON file as a list of objects.

    Uses ``pandas.DataFrame.to_json`` with ``orient="records"`` so the output
    matches the contract's JSON format (a JSON array of student objects) and
    verifies that ``dropout_risk_score`` is present in the DataFrame.

    Args:
        df: Cleaned student DataFrame containing ``dropout_risk_score``.
        output_path: Destination file path for the generated JSON file.

    Returns:
        Resolved ``Path`` to the written JSON file.

    Raises:
        TypeError: If ``df`` is not a pandas DataFrame.
        ValueError: If ``dropout_risk_score`` is missing from ``df.columns``.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Expected 'df' to be a pandas DataFrame.")

    if "dropout_risk_score" not in df.columns:
        raise ValueError(
            "Required column 'dropout_risk_score' is missing from DataFrame."
        )

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    df.to_json(
        path_or_buf=destination,
        orient="records",
        indent=2,
        force_ascii=False,
    )
    return destination

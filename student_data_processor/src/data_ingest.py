"""Data ingestion and cleaning module for Gram Shiksha Seva.

Generates sample messy student data and provides ``clean_student_data`` to
produce a deduplicated, type-normalized, and imputed pandas DataFrame ready
for downstream ML dropout-risk prediction.
"""

from __future__ import annotations

import csv
import random
from pathlib import Path
from typing import Union

import pandas as pd

DEFAULT_RAW_DATA_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "raw_student_data.csv"
)

CSV_COLUMNS = [
    "student_id",
    "village_code",
    "grade",
    "attendance_rate",
    "parent_education",
    "household_income_group",
    "distance_to_school_km",
    "extra_curricular_activities",
    "previous_year_grade_avg",
    "dropout_risk_score",
]

PARENT_EDUCATION_YEARS: dict[str, int] = {
    "none": 0,
    "no formal education": 0,
    "primary": 5,
    "middle": 8,
    "middle school": 8,
    "high school": 12,
    "secondary": 12,
    "degree": 15,
    "graduate": 15,
    "postgraduate": 17,
}


def generate_dummy_csv(
    output_path: Union[str, Path] = DEFAULT_RAW_DATA_PATH,
    num_rows: int = 40,
    seed: int = 42,
) -> Path:
    """Create a dummy raw student CSV file with realistic messy data.

    Generates between 30 and 50 rows (default 40) containing duplicate
    ``student_id`` entries, blank ``attendance_rate`` and
    ``dropout_risk_score`` cells, and text/missing ``parent_education`` values.

    Args:
        output_path: Destination path for the generated CSV file.
        num_rows: Total number of data rows to write (must be 30-50).
        seed: Random seed for reproducible dummy data.

    Returns:
        The resolved ``Path`` to the written CSV file.
    """
    if not 30 <= num_rows <= 50:
        raise ValueError("num_rows must be between 30 and 50 inclusive.")

    rng = random.Random(seed)
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)

    villages = ["VLG-01", "VLG-02", "VLG-03", "VLG-04", "VLG-05"]
    education_levels = ["Primary", "High School", "Degree", "Middle School", "None", ""]
    income_groups = ["Low", "Lower-Middle", "Middle"]
    activities = ["Sports", "Arts", "Science Club", "Music", "None"]

    unique_count = num_rows - 4
    rows: list[list[object]] = []

    for idx in range(1, unique_count + 1):
        student_id = f"STU-{idx:04d}"
        village_code = rng.choice(villages)
        grade = rng.randint(1, 10)
        attendance_rate: object = (
            "" if idx % 6 == 0 else round(rng.uniform(0.45, 0.99), 2)
        )
        parent_education = rng.choice(education_levels)
        income_group = rng.choice(income_groups)
        distance_km = round(rng.uniform(0.5, 12.0), 1)
        extracurricular = rng.choice(activities)
        prev_grade_avg = round(rng.uniform(35.0, 95.0), 1)
        dropout_risk: object = (
            "" if idx % 7 == 0 else round(rng.uniform(0.05, 0.95), 2)
        )
        rows.append(
            [
                student_id,
                village_code,
                grade,
                attendance_rate,
                parent_education,
                income_group,
                distance_km,
                extracurricular,
                prev_grade_avg,
                dropout_risk,
            ]
        )

    # Inject duplicate student_id rows to simulate manual data-entry repeats.
    for dup_idx in range(4):
        duplicate_row = list(rows[dup_idx * 3])
        duplicate_row[3] = round(rng.uniform(0.45, 0.99), 2)
        rows.append(duplicate_row)

    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(CSV_COLUMNS)
        writer.writerows(rows)

    return target


def _parse_parent_education(value: object) -> float | None:
    """Map a text or numeric parent_education value to years of schooling."""
    if pd.isna(value):
        return None
    text = str(value).strip()
    if not text:
        return None

    lowered = text.lower()
    if lowered in PARENT_EDUCATION_YEARS:
        return float(PARENT_EDUCATION_YEARS[lowered])

    try:
        return float(text)
    except ValueError:
        return None


def _clean_unit_float_column(series: pd.Series) -> pd.Series:
    """Coerce a series to float in [0.0, 1.0] and impute NaNs with the mean."""
    numeric = pd.to_numeric(series, errors="coerce").clip(lower=0.0, upper=1.0)
    mean_val = numeric.mean()
    fill_value = 0.0 if pd.isna(mean_val) else float(mean_val)
    return numeric.fillna(fill_value).astype(float)


def clean_student_data(file_path: Union[str, Path]) -> pd.DataFrame:
    """Load raw student CSV data and return a cleaned pandas DataFrame.

    Cleaning steps:
    1. Drop duplicate ``student_id`` rows, keeping the first occurrence.
    2. Convert ``parent_education`` labels to numeric years (int), imputing
       missing/unrecognized values with the column median (or 0 if all missing).
    3. Convert ``attendance_rate`` to float in [0, 1] and impute NaNs with mean.
    4. Convert ``dropout_risk_score`` to float in [0, 1] and impute NaNs with mean.

    Args:
        file_path: Path to the raw student CSV file.

    Returns:
        Cleaned ``pandas.DataFrame``.
    """
    df = pd.read_csv(file_path)

    # 1. Deduplicate by student_id, keeping first occurrence.
    df = df.drop_duplicates(subset=["student_id"], keep="first").reset_index(drop=True)

    # 2. Normalize parent_education to integer years.
    parsed_edu = df["parent_education"].map(_parse_parent_education)
    median_edu = parsed_edu.median()
    edu_fill = 0.0 if pd.isna(median_edu) else float(median_edu)
    df["parent_education"] = parsed_edu.fillna(edu_fill).round().astype(int)

    # 3 & 4. Normalize attendance_rate and dropout_risk_score to [0, 1] floats.
    df["attendance_rate"] = _clean_unit_float_column(df["attendance_rate"])
    df["dropout_risk_score"] = _clean_unit_float_column(df["dropout_risk_score"])

    return df


if __name__ == "__main__":
    csv_path = generate_dummy_csv()
    cleaned_df = clean_student_data(csv_path)
    print(f"Generated raw CSV at: {csv_path}")
    print(f"Cleaned DataFrame shape: {cleaned_df.shape}")
    print(cleaned_df.head())

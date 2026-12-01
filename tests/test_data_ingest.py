"""Unit tests for student_data_processor.src.data_ingest."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from student_data_processor.src.data_ingest import (
    CSV_COLUMNS,
    DEFAULT_RAW_DATA_PATH,
    clean_student_data,
    generate_dummy_csv,
)


class TestDataIngest(unittest.TestCase):
    """Verify CSV generation and cleaning against all acceptance criteria."""

    def test_default_raw_csv_exists_and_has_expected_shape(self) -> None:
        self.assertTrue(
            DEFAULT_RAW_DATA_PATH.exists(),
            f"Expected raw CSV at {DEFAULT_RAW_DATA_PATH}",
        )
        raw_df = pd.read_csv(DEFAULT_RAW_DATA_PATH)
        self.assertGreaterEqual(len(raw_df), 30)
        self.assertLessEqual(len(raw_df), 50)
        self.assertEqual(list(raw_df.columns), CSV_COLUMNS)
        # Confirm messy data is actually present in raw CSV.
        self.assertTrue(raw_df["student_id"].duplicated().any())
        self.assertTrue(raw_df["attendance_rate"].isna().any())
        self.assertTrue(raw_df["dropout_risk_score"].isna().any())
        self.assertTrue(raw_df["parent_education"].dtype == object)

    def test_clean_student_data_acceptance_criteria(self) -> None:
        cleaned = clean_student_data(DEFAULT_RAW_DATA_PATH)
        self.assertIsInstance(cleaned, pd.DataFrame)

        # Criterion 3: No duplicate student_ids.
        self.assertFalse(cleaned["student_id"].duplicated().any())

        # Criterion 4: parent_education is integer years with no NaNs.
        self.assertTrue(pd.api.types.is_integer_dtype(cleaned["parent_education"]))
        self.assertFalse(cleaned["parent_education"].isna().any())

        # Criterion 5: attendance_rate is float in [0, 1] with no NaNs.
        self.assertTrue(pd.api.types.is_float_dtype(cleaned["attendance_rate"]))
        self.assertFalse(cleaned["attendance_rate"].isna().any())
        self.assertTrue(((cleaned["attendance_rate"] >= 0.0) & (cleaned["attendance_rate"] <= 1.0)).all())

        # Criterion 6: dropout_risk_score is float in [0, 1] with no NaNs.
        self.assertTrue(pd.api.types.is_float_dtype(cleaned["dropout_risk_score"]))
        self.assertFalse(cleaned["dropout_risk_score"].isna().any())
        self.assertTrue(((cleaned["dropout_risk_score"] >= 0.0) & (cleaned["dropout_risk_score"] <= 1.0)).all())

    def test_clean_student_data_keep_first_and_mean_imputation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_file = Path(tmp_dir) / "sample.csv"
            csv_file.write_text(
                "\n".join(
                    [
                        ",".join(CSV_COLUMNS),
                        "S1,V1,5,0.80,Primary,Low,2.0,Sports,70.0,0.20",
                        "S1,V1,5,0.20,Degree,Low,2.0,Sports,70.0,0.90",
                        "S2,V2,6,,High School,Middle,3.5,Arts,60.0,",
                        "S3,V3,7,0.60,Degree,Low,1.0,None,80.0,0.40",
                        "S4,V4,8,0.40,,Low,4.0,Music,55.0,0.60",
                    ]
                ),
                encoding="utf-8",
            )
            cleaned = clean_student_data(csv_file)

            # S1 duplicate dropped keeping first (0.80 attendance, Primary -> 5).
            self.assertEqual(list(cleaned["student_id"]), ["S1", "S2", "S3", "S4"])
            self.assertEqual(cleaned.loc[0, "parent_education"], 5)
            self.assertAlmostEqual(cleaned.loc[0, "attendance_rate"], 0.80)

            # S2 attendance_rate imputed with mean of [0.80, 0.60, 0.40] = 0.60.
            self.assertAlmostEqual(cleaned.loc[1, "attendance_rate"], 0.60)
            # S2 dropout_risk_score imputed with mean of [0.20, 0.40, 0.60] = 0.40.
            self.assertAlmostEqual(cleaned.loc[1, "dropout_risk_score"], 0.40)

            # S4 missing parent_education imputed with median of [5, 12, 15] = 12.
            self.assertEqual(cleaned.loc[3, "parent_education"], 12)

    def test_generate_dummy_csv_validates_row_bounds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            out = Path(tmp_dir) / "bad.csv"
            with self.assertRaises(ValueError):
                generate_dummy_csv(out, num_rows=10)
            with self.assertRaises(ValueError):
                generate_dummy_csv(out, num_rows=60)


if __name__ == "__main__":
    unittest.main()

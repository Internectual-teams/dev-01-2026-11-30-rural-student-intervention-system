"""Unit and integration tests for student_data_processor.src.data_export."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from run_pipeline import run_pipeline
from student_data_processor.src.data_export import export_cleaned_data_json
from student_data_processor.src.data_ingest import CSV_COLUMNS, generate_dummy_csv


class TestDataExport(unittest.TestCase):
    """Verify export_cleaned_data_json and run_pipeline against acceptance criteria."""

    def test_exports_valid_json_list_of_objects_with_dropout_risk_score(self) -> None:
        df = pd.DataFrame(
            [
                {
                    "student_id": "STU-0001",
                    "village_code": "VLG-01",
                    "grade": 6,
                    "attendance_rate": 0.88,
                    "parent_education": 8,
                    "household_income_group": "Low",
                    "distance_to_school_km": 2.1,
                    "extra_curricular_activities": "Sports",
                    "previous_year_grade_avg": 74.0,
                    "dropout_risk_score": 0.18,
                },
                {
                    "student_id": "STU-0002",
                    "village_code": "VLG-02",
                    "grade": 7,
                    "attendance_rate": 0.62,
                    "parent_education": 5,
                    "household_income_group": "Middle",
                    "distance_to_school_km": 4.5,
                    "extra_curricular_activities": "None",
                    "previous_year_grade_avg": 51.5,
                    "dropout_risk_score": 0.68,
                },
            ]
        )

        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "nested" / "cleaned_student_data.json"
            result = export_cleaned_data_json(df, output_path)

            self.assertEqual(result, output_path)
            self.assertTrue(output_path.exists())

            records = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertIsInstance(records, list)
            self.assertEqual(len(records), 2)
            for record in records:
                self.assertIsInstance(record, dict)
                self.assertIn("dropout_risk_score", record)
            self.assertEqual(records[0]["student_id"], "STU-0001")
            self.assertAlmostEqual(records[1]["dropout_risk_score"], 0.68)

    def test_raises_value_error_when_dropout_risk_score_missing(self) -> None:
        df = pd.DataFrame([{"student_id": "STU-0001", "grade": 6}])
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "cleaned_student_data.json"
            with self.assertRaises(ValueError):
                export_cleaned_data_json(df, output_path)

    def test_raises_type_error_for_non_dataframe(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "cleaned_student_data.json"
            with self.assertRaises(TypeError):
                export_cleaned_data_json([{"dropout_risk_score": 0.2}], output_path)  # type: ignore[arg-type]

    def test_run_pipeline_produces_valid_json_matching_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            raw_path = Path(tmp_dir) / "raw_student_data.csv"
            json_path = Path(tmp_dir) / "cleaned_student_data.json"
            generate_dummy_csv(raw_path, num_rows=35, seed=42)

            exported = run_pipeline(input_path=raw_path, output_path=json_path)
            self.assertEqual(exported, json_path)
            self.assertTrue(json_path.exists())

            records = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertIsInstance(records, list)
            self.assertGreater(len(records), 0)
            for record in records:
                self.assertIsInstance(record, dict)
                self.assertIn("dropout_risk_score", record)
                self.assertEqual(list(record.keys()), CSV_COLUMNS)


if __name__ == "__main__":
    unittest.main()

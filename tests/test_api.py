"""Unit tests for student_data_processor.src.api."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from student_data_processor.src import api
from student_data_processor.src.api import get_feedback_by_student_id


class TestGetFeedbackByStudentId(unittest.TestCase):
    """Test cases for get_feedback_by_student_id."""

    def setUp(self) -> None:
        self.sample_records = [
            {
                "feedback_id": "FB-1001",
                "student_id": "STU-001",
                "observation": "Missed 4 consecutive days during harvest.",
                "risk_level": "high",
            },
            {
                "feedback_id": "FB-1002",
                "student_id": "STU-002",
                "observation": "Regular attendance.",
                "risk_level": "low",
            },
            {
                "feedback_id": "FB-1003",
                "student_id": "STU-001",
                "observation": "Resumed classes after follow-up.",
                "risk_level": "medium",
            },
        ]

    def test_existing_student_id_returns_matching_records(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            store_path = Path(tmp_dir) / "feedback_store.json"
            store_path.write_text(json.dumps(self.sample_records), encoding="utf-8")

            with patch.object(api, "DEFAULT_FEEDBACK_STORE", store_path):
                result = get_feedback_by_student_id("STU-001")

            self.assertEqual(len(result), 2)
            self.assertTrue(all(item["student_id"] == "STU-001" for item in result))
            self.assertEqual([item["feedback_id"] for item in result], ["FB-1001", "FB-1003"])

    def test_non_existing_student_id_returns_empty_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            store_path = Path(tmp_dir) / "feedback_store.json"
            store_path.write_text(json.dumps(self.sample_records), encoding="utf-8")

            with patch.object(api, "DEFAULT_FEEDBACK_STORE", store_path):
                result = get_feedback_by_student_id("STU-999")

            self.assertEqual(result, [])

    def test_missing_feedback_store_returns_empty_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            missing_path = Path(tmp_dir) / "does_not_exist.json"

            with patch.object(api, "DEFAULT_FEEDBACK_STORE", missing_path):
                result = get_feedback_by_student_id("STU-001")

            self.assertEqual(result, [])

    def test_empty_feedback_store_file_returns_empty_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            empty_path = Path(tmp_dir) / "feedback_store.json"
            empty_path.write_text("", encoding="utf-8")

            with patch.object(api, "DEFAULT_FEEDBACK_STORE", empty_path):
                result = get_feedback_by_student_id("STU-001")

            self.assertEqual(result, [])

    def test_whitespace_only_feedback_store_returns_empty_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            whitespace_path = Path(tmp_dir) / "feedback_store.json"
            whitespace_path.write_text("   \n\t  ", encoding="utf-8")

            with patch.object(api, "DEFAULT_FEEDBACK_STORE", whitespace_path):
                result = get_feedback_by_student_id("STU-001")

            self.assertEqual(result, [])

    def test_empty_json_array_returns_empty_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            array_path = Path(tmp_dir) / "feedback_store.json"
            array_path.write_text("[]", encoding="utf-8")

            with patch.object(api, "DEFAULT_FEEDBACK_STORE", array_path):
                result = get_feedback_by_student_id("STU-001")

            self.assertEqual(result, [])

    def test_invalid_json_returns_empty_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            invalid_path = Path(tmp_dir) / "feedback_store.json"
            invalid_path.write_text("{not valid json", encoding="utf-8")

            with patch.object(api, "DEFAULT_FEEDBACK_STORE", invalid_path):
                result = get_feedback_by_student_id("STU-001")

            self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()

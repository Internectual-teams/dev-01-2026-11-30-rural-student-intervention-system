"""API module for retrieving and processing student feedback data."""

import json
from pathlib import Path
from typing import Any

DEFAULT_FEEDBACK_STORE = (
    Path(__file__).resolve().parent.parent / "data" / "feedback_store.json"
)


def get_feedback_by_student_id(
    student_id: str,
    feedback_store_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    """Retrieve all feedback entries for a given student ID.

    Loads feedback records from ``student_data_processor/data/feedback_store.json``
    (or ``feedback_store_path`` if provided) and returns a list of dictionaries
    matching ``student_id``. Returns an empty list if the file is missing,
    empty, invalid JSON, or no matching records exist.

    Args:
        student_id: The unique identifier of the student.
        feedback_store_path: Optional override path to the JSON feedback store.

    Returns:
        A list of feedback dictionaries for the specified student.
    """
    if not isinstance(student_id, str) or not student_id.strip():
        return []

    store_path = (
        Path(feedback_store_path)
        if feedback_store_path is not None
        else DEFAULT_FEEDBACK_STORE
    )

    try:
        raw_content = store_path.read_text(encoding="utf-8").strip()
    except (FileNotFoundError, OSError):
        return []

    if not raw_content:
        return []

    try:
        entries = json.loads(raw_content)
    except json.JSONDecodeError:
        return []

    if not isinstance(entries, list):
        return []

    return [
        entry
        for entry in entries
        if isinstance(entry, dict) and entry.get("student_id") == student_id
    ]

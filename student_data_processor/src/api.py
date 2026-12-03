"""API module for receiving and storing field worker feedback."""

import json
from pathlib import Path
from typing import Any

REQUIRED_KEYS = (
    "student_id",
    "field_worker_id",
    "feedback_date",
    "observation_summary",
)

FEEDBACK_STORE_PATH = Path(__file__).resolve().parent.parent / "data" / "feedback_store.json"

SUCCESS_RESPONSE = {
    "status": "success",
    "message": "Feedback recorded successfully.",
}
ERROR_RESPONSE = {
    "status": "error",
    "message": "Invalid data provided.",
}


def _is_valid_feedback(feedback_data: Any) -> bool:
    """Validate that feedback_data is a dict with all required non-empty fields."""
    if not isinstance(feedback_data, dict):
        return False

    for key in REQUIRED_KEYS:
        if key not in feedback_data:
            return False
        value = feedback_data[key]
        if value is None:
            return False
        if isinstance(value, str) and not value.strip():
            return False

    return True


def _load_or_init_store(store_path: Path) -> list[dict[str, Any]]:
    """Initialize the feedback store as an empty JSON list if missing, then load it."""
    store_path.parent.mkdir(parents=True, exist_ok=True)
    if not store_path.exists():
        store_path.write_text("[]", encoding="utf-8")
        return []

    content = store_path.read_text(encoding="utf-8").strip()
    if not content:
        store_path.write_text("[]", encoding="utf-8")
        return []

    data = json.loads(content)
    if not isinstance(data, list):
        raise ValueError("Feedback store must contain a JSON list.")
    return data


def store_feedback_entry(feedback_data: dict) -> dict:
    """Validate and persist a structured field worker feedback entry.

    Args:
        feedback_data: Dictionary containing student_id, field_worker_id,
            feedback_date, and observation_summary (plus any optional metadata).

    Returns:
        A status dictionary indicating success or validation error.
    """
    if not _is_valid_feedback(feedback_data):
        return dict(ERROR_RESPONSE)

    entries = _load_or_init_store(FEEDBACK_STORE_PATH)
    entries.append(feedback_data)
    FEEDBACK_STORE_PATH.write_text(
        json.dumps(entries, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return dict(SUCCESS_RESPONSE)

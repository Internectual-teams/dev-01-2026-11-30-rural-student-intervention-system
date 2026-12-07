"""Unit tests for student_data_processor.src.api."""

import json
import pytest

from student_data_processor.src import api


@pytest.fixture
def isolated_store(tmp_path, monkeypatch):
    """Redirect FEEDBACK_STORE_PATH to a temporary file for each test."""
    store_path = tmp_path / "data" / "feedback_store.json"
    monkeypatch.setattr(api, "FEEDBACK_STORE_PATH", store_path)
    return store_path


def _sample_feedback(**overrides):
    data = {
        "student_id": "STU-1042",
        "field_worker_id": "FW-07",
        "feedback_date": "2026-12-03",
        "observation_summary": "Missed 4 consecutive days due to harvest season; family open to evening bridge classes.",
    }
    data.update(overrides)
    return data


def test_store_feedback_initializes_file_and_saves_valid_entry(isolated_store):
    assert not isolated_store.exists()

    payload = _sample_feedback()
    response = api.store_feedback_entry(payload)

    assert response == {
        "status": "success",
        "message": "Feedback recorded successfully.",
    }
    assert isolated_store.exists()

    stored = json.loads(isolated_store.read_text(encoding="utf-8"))
    assert stored == [payload]


def test_store_feedback_appends_to_existing_entries(isolated_store):
    first = _sample_feedback(student_id="STU-1001")
    second = _sample_feedback(
        student_id="STU-1002",
        intervention_suggested="Assign peer mentor and schedule home visit.",
    )

    assert api.store_feedback_entry(first)["status"] == "success"
    assert api.store_feedback_entry(second)["status"] == "success"

    stored = json.loads(isolated_store.read_text(encoding="utf-8"))
    assert len(stored) == 2
    assert stored == [first, second]


@pytest.mark.parametrize("missing_key", api.REQUIRED_KEYS)
def test_store_feedback_rejects_missing_required_key(isolated_store, missing_key):
    payload = _sample_feedback()
    del payload[missing_key]

    response = api.store_feedback_entry(payload)

    assert response == {
        "status": "error",
        "message": "Invalid data provided.",
    }
    assert not isolated_store.exists()


@pytest.mark.parametrize("bad_value", [None, "", "   "])
def test_store_feedback_rejects_empty_or_none_required_values(isolated_store, bad_value):
    payload = _sample_feedback(observation_summary=bad_value)

    response = api.store_feedback_entry(payload)

    assert response == {
        "status": "error",
        "message": "Invalid data provided.",
    }
    assert not isolated_store.exists()


@pytest.mark.parametrize("bad_payload", [{}, None, ["not", "a", "dict"], "invalid"])
def test_store_feedback_rejects_empty_or_non_dict_payload(isolated_store, bad_payload):
    response = api.store_feedback_entry(bad_payload)

    assert response == {
        "status": "error",
        "message": "Invalid data provided.",
    }
    assert not isolated_store.exists()


def test_load_or_init_store_creates_empty_list_when_missing(isolated_store):
    assert not isolated_store.exists()

    entries = api._load_or_init_store(isolated_store)

    assert entries == []
    assert isolated_store.exists()
    assert json.loads(isolated_store.read_text(encoding="utf-8")) == []

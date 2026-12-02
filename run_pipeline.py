"""Pipeline script integrating student data cleaning and JSON export."""

from __future__ import annotations

from pathlib import Path
from typing import Union

from student_data_processor.src.data_export import (
    DEFAULT_CLEANED_JSON_PATH,
    export_cleaned_data_json,
)
from student_data_processor.src.data_ingest import (
    DEFAULT_RAW_DATA_PATH,
    clean_student_data,
    generate_dummy_csv,
)


def run_pipeline(
    input_path: Union[str, Path] = DEFAULT_RAW_DATA_PATH,
    output_path: Union[str, Path] = DEFAULT_CLEANED_JSON_PATH,
) -> Path:
    """Run the student data cleaning and JSON export pipeline.

    Generates the raw CSV via ``generate_dummy_csv`` if ``input_path`` does not
    already exist, cleans it with ``clean_student_data``, and exports the
    resulting DataFrame to JSON via ``export_cleaned_data_json``.

    Args:
        input_path: Path to the raw student CSV file.
        output_path: Destination path for ``cleaned_student_data.json``.

    Returns:
        Path to the generated JSON file.
    """
    raw_path = Path(input_path)
    if not raw_path.exists():
        generate_dummy_csv(raw_path)

    cleaned_df = clean_student_data(raw_path)
    return export_cleaned_data_json(cleaned_df, output_path)


if __name__ == "__main__":
    exported_path = run_pipeline()
    print(f"Exported cleaned student data to: {exported_path}")

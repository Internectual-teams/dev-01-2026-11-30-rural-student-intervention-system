"""PY-0002-W2-01: Ingest and Clean Raw Student Data"""

from student_data_processor.src.data_ingest import (
    DEFAULT_RAW_DATA_PATH,
    clean_student_data,
    generate_dummy_csv,
)


def main():
    csv_path = generate_dummy_csv(DEFAULT_RAW_DATA_PATH)
    cleaned_df = clean_student_data(csv_path)
    print(f"Raw CSV generated at: {csv_path}")
    print(f"Cleaned rows: {len(cleaned_df)}, columns: {len(cleaned_df.columns)}")
    print(cleaned_df.dtypes)


if __name__ == "__main__":
    main()

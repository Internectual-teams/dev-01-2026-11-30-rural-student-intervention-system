# Rural Student Intervention System

**Team-Alpha** · Internectual Project Team · Sprint 2026-11-30 to 2026-12-06

## Client: Gram Shiksha Seva

Gram Shiksha Seva is an NGO dedicated to improving education in remote Indian villages. They run various programs, but student dropout rates remain a challenge. They currently collect student data manually, which makes it hard to identify at-risk students proactively. They need a system to predict dropout risk based on available data, streamline the collection of field worker observations, and provide immediate, context-aware intervention suggestions to their on-ground teams.

**Sprint goal:** To develop a system that identifies students at high risk of dropping out and assists field workers with structured feedback collection and intervention suggestions.

## Team and parts

- **Ajithkumar**: Student Dropout Risk Prediction Model

- **Chaithanya Kumar Mandula**: Field Worker Interaction Agent & Intervention Suggester (integration owner this week)

- **Divi Venkata Jeswanth Kumar **: Student Data Processor & API

## Contract between the parts

## Repository Structure

```
internectual-gss-intervention/
├── README.md
├── student_data_processor/  # Divi's part
│   ├── src/
│   ├── data/
│   └── tests/
├── dropout_predictor/       # Ajithkumar's part
│   ├── src/
│   ├── models/
│   ├── data/
│   └── tests/
└── field_agent/             # Chaithanya's part (Integration Owner)
    ├── src/
    ├── data/
    └── tests/
```

## Interfaces

### 1. Student Data Processor (Divi) to Dropout Predictor (Ajithkumar)
*   **Interface Type:** JSON file
*   **File Path:** `student_data_processor/data/cleaned_student_data.json`
*   **Description:** This file will contain cleaned and preprocessed student data, ready for model training and prediction.
*   **JSON Format (list of objects):**
    ```json
    [
      {
        "student_id": "S001",
        "village_code": "V001",
        "grade": 8,
        "attendance_avg": 0.85,
        "parent_education_years": 5,
        "household_income_group": "low",
        "distance_to_school_km": 2.5,
        "extra_curricular_participation": 3,
        "previous_year_grade_avg": 68.5,
        "dropout_risk_score": 0.72  // Present only in training data for Ajithkumar, mock for others
      },
      // ... more student records
    ]
    ```
    *   `student_id`: Unique identifier (string)
    *   `village_code`: Code for the village (string)
    *   `grade`: Current academic grade (integer)
    *   `attendance_avg`: Average attendance percentage (float, 0-1)
    *   `parent_education_years`: Average years of education for parents (integer)
    *   `household_income_group`: 'low', 'medium', 'high' (string)
    *   `distance_to_school_km`: Distance to school in km (float)
    *   `extra_curricular_participation`: Number of extracurricular activities (integer)
    *   `previous_year_grade_avg`: Average grade from the previous year (float, 0-100)
    *   `dropout_risk_score`: A continuous score between 0 and 1 indicating risk (1 = high risk). This will be the target variable for Ajithkumar's model. It will only be present in the training dataset produced by Divi and absent in data meant for live prediction.

### 2. Dropout Predictor (Ajithkumar) to Field Agent (Chaithanya)
*   **Interface Type:** Python function call (mocked for development)
*   **Function Signature:** `dropout_predictor.src.predict.predict_risk(student_features: dict) -> float`
*   **Description:** The `predict_risk` function takes a dictionary of student features (matching the `cleaned_student_data.json` format, but without `student_id` and `dropout_risk_score`) and returns a single dropout risk score.
*   **Example Call (mocked):**
    ```python
    # In field_agent/src/agent.py
    # ...
    # Using a mock for local development before integration
    # from dropout_predictor.src.predict import predict_risk
    def mock_predict_risk(student_features: dict) -> float:
        # Simple mock logic for testing
        if student_features.get("attendance_avg", 0) < 0.6:
            return 0.85
        return 0.30

    # When integrating, replace mock_predict_risk with the actual function
    # risk_score = predict_risk(student_data)
    risk_score = mock_predict_risk(student_data)
    ```

### 3. Field Agent (Chaithanya) to Student Data Processor (Divi)
*   **Interface Type:** API endpoint (mocked for development)
*   **Endpoint:** POST `/feedback`
*   **Request JSON:**
    ```json
    {
      "student_id": "S001",
      "field_worker_id": "FW007",
      "feedback_date": "2024-07-26",
      "intervention_suggested": "Mentorship program",
      "actual_action_taken": "Discussed with parents",
      "observation_summary": "Student appears withdrawn in class; parents expressed financial difficulties.",
      "dropout_risk_at_feedback": 0.72
    }
    ```
    *   `student_id`: Unique identifier of the student (string)
    *   `field_worker_id`: Identifier of the field worker (string)
    *   `feedback_date`: Date of feedback (string, YYYY-MM-DD)
    *   `intervention_suggested`: Suggestion provided by the agent (string)
    *   `actual_action_taken`: Action taken by the field worker (string)
    *   `observation_summary`: Field worker's qualitative observation (string)
    *   `dropout_risk_at_feedback`: Risk score at the time of feedback (float)
*   **Response JSON (Success):**
    ```json
    {
      "status": "success",
      "message": "Feedback recorded successfully."
    }
    ```
*   **Response JSON (Error):**
    ```json
    {
      "status": "error",
      "message": "Invalid data provided."
    }
    ```
*   **Mock Implementation for Chaithanya's development:**
    Chaithanya should implement a local function `mock_post_feedback(feedback_data: dict) -> dict` that appends the `feedback_data` to a local JSON file (e.g., `field_agent/data/mock_feedback_store.json`) and returns a success response. Divi's API will replace this mock.

## Shared Files

| File                                          | Produced by        | Used by             | Ready by Day | Sample Copy Each Consumer Starts With
| :-------------------------------------------- | :----------------- | :------------------ | :----------- | :------------------------------------
| `student_data_processor/data/cleaned_student_data.json` | Divi               | Ajithkumar, Chaithanya (for mock data) | 2            | `[{"student_id": "S001", "village_code": "V001", "grade": 8, "attendance_avg": 0.85, "parent_education_years": 5, "household_income_group": "low", "distance_to_school_km": 2.5, "extra_curricular_participation": 3, "previous_year_grade_avg": 68.5, "dropout_risk_score": 0.72}]` (Ajithkumar); `[{"student_id": "S002", "village_code": "V002", "grade": 7, "attendance_avg": 0.55, "parent_education_years": 2, "household_income_group": "low", "distance_to_school_km": 5.0, "extra_curricular_participation": 1, "previous_year_grade_avg": 45.0}]` (Chaithanya, for prediction input)
| `field_agent/data/mock_feedback_store.json`   | Chaithanya         | Divi (for API testing) | 3            | `[]`

## How to Run the Product

1.  **Clone the repository:**
    ```bash
    git clone <YOUR_REPO_URL>
    cd internectual-gss-intervention
    ```
2.  **Set up `student_data_processor` (Divi's part):**
    *   Navigate to `student_data_processor/`.
    *   Follow the `README.md` instructions to generate `cleaned_student_data.json` and start the local API endpoint (if applicable).
    *   For local testing, Divi's API should be callable from a Python script or cURL, mimicking `POST /feedback`.
3.  **Set up `dropout_predictor` (Ajithkumar's part):**
    *   Navigate to `dropout_predictor/`.
    *   Ensure `student_data_processor/data/cleaned_student_data.json` (or a sample copy) is available.
    *   Follow the `README.md` instructions to train the model and make `predict_risk` callable.
4.  **Set up `field_agent` (Chaithanya's part):**
    *   Navigate to `field_agent/`.
    *   Ensure mock data files (`mock_risk_predictions.json`, `mock_feedback_store.json`) are present.
    *   Follow the `README.md` instructions to run the AI agent interaction script.
5.  **Integration (Chaithanya):**
    *   Once all individual parts are working, Chaithanya will modify `field_agent/src/agent.py` to call Divi's API for feedback storage and Ajithkumar's `predict_risk` function for dropout risk scores, replacing the mocks.
    *   The final integrated application should be runnable from the `field_agent` directory's `README.md` and demonstrate end-to-end functionality.
    *   The README will include instructions for running the integrated system and screenshots/screen recording of its operation.


## How we work

1. Create a branch named after your ticket key (for example `aiml-07-w5-02`). Never push directly to `main`.

2. Build your ticket in your part's folder. Commit often with clear messages.

3. Open a pull request into `main` and submit the PR link on your ticket in the Internectual workspace.

4. Review one teammate's pull request every week (comment and approve).

5. The integration owner merges approved pull requests, makes everything run together, updates this README with run steps and the live demo link.



_This repository is private during the sprint and becomes public afterwards so you can show it in your portfolio._
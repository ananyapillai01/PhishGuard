
import json
from pathlib import Path

import joblib
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]

TEST_PATH = PROJECT_ROOT / "data" / "processed" / "test.csv"

MODEL_PATH = (
    PROJECT_ROOT
    / "artifacts"
    / "models"
    / "phishguard_best_model.joblib"
)

REPORT_DIR = PROJECT_ROOT / "reports" / "generated"

def analyze_errors():
    if not TEST_PATH.exists():
        raise FileNotFoundError(f"Test dataset not found: {TEST_PATH}")

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Trained model not found: {MODEL_PATH}")

    df = pd.read_csv(TEST_PATH)

    required_columns = {"source_id", "email_text", "label"}

    if not required_columns.issubset(df.columns):
        raise ValueError(
            f"Test dataset must contain columns: {required_columns}"
        )

    df = df.dropna(subset=["email_text", "label"]).copy()

    X_test = df[["email_text"]].astype(str)
    y_test = df["label"].astype(str)

    if set(y_test.unique()) != {"safe", "phishing"}:
        raise ValueError(
            "Test dataset must contain both safe and phishing labels."
        )

    print(f"Test samples: {len(df)}")
    print("Loading trained model...")

    model = joblib.load(MODEL_PATH)

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)

    classes = list(model.classes_)

    if "phishing" not in classes:
        raise ValueError("The trained model has no phishing class.")

    phishing_index = classes.index("phishing")
    phishing_scores = probabilities[:, phishing_index]

    results = pd.DataFrame({
        "source_id": df["source_id"].values,
        "actual_label": y_test.values,
        "predicted_label": predictions,
        "phishing_score": phishing_scores.round(4),
        "email_text": df["email_text"].values,
    })

    results["error_type"] = None

    false_positive = (
        (results["actual_label"] == "safe")
        & (results["predicted_label"] == "phishing")
    )

    false_negative = (
        (results["actual_label"] == "phishing")
        & (results["predicted_label"] == "safe")
    )

    results.loc[false_positive, "error_type"] = "false_positive"
    results.loc[false_negative, "error_type"] = "false_negative"

    errors = results[results["error_type"].notna()].copy()

    false_positive_scores = errors.loc[
        errors["error_type"] == "false_positive",
        "phishing_score",
    ]

    false_negative_scores = errors.loc[
        errors["error_type"] == "false_negative",
        "phishing_score",
    ]

    summary = {
        "test_samples": int(len(results)),
        "correct_predictions": int(len(results) - len(errors)),
        "total_errors": int(len(errors)),
        "false_positives": int(false_positive.sum()),
        "false_negatives": int(false_negative.sum()),
        "false_positive_mean_phishing_score": (
            round(float(false_positive_scores.mean()), 4)
            if not false_positive_scores.empty else None
        ),
        "false_negative_mean_phishing_score": (
            round(float(false_negative_scores.mean()), 4)
            if not false_negative_scores.empty else None
        ),
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    errors_path = REPORT_DIR / "error_analysis.csv"
    summary_path = REPORT_DIR / "error_analysis_summary.json"

    errors.to_csv(errors_path, index=False)

    with open(summary_path, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print("\nERROR ANALYSIS SUMMARY")
    print("======================")

    for key, value in summary.items():
        print(f"{key}: {value}")

    print("\nGenerated files:")
    print(errors_path)
    print(summary_path)

if __name__ == "__main__":
    analyze_errors()
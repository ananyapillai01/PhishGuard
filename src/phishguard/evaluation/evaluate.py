
import json
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
    precision_score,
    recall_score,
    f1_score,
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]

TEST_PATH = PROJECT_ROOT / "data" / "processed" / "test.csv"
MODEL_PATH = (
    PROJECT_ROOT
    / "artifacts"
    / "models"
    / "phishguard_best_model.joblib"
)

REPORT_DIR = PROJECT_ROOT / "reports" / "generated"

LABELS = ["safe", "phishing"]


def load_test_data():
    if not TEST_PATH.exists():
        raise FileNotFoundError(
            f"Test dataset not found: {TEST_PATH}"
        )

    df = pd.read_csv(TEST_PATH)

    required_columns = {"email_text", "label"}

    if not required_columns.issubset(df.columns):
        raise ValueError(
            f"Test dataset must contain columns: {required_columns}"
        )

    df = df.dropna(subset=["email_text", "label"]).copy()

    X = df[["email_text"]].astype(str)
    y = df["label"].astype(str)

    if set(y.unique()) != set(LABELS):
        raise ValueError(
            "Test dataset must contain both safe and phishing labels."
        )

    return X, y


def evaluate_saved_model():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}"
        )

    X_test, y_test = load_test_data()

    print(f"Test samples: {len(X_test)}")
    print("Loading trained model...\n")

    model = joblib.load(MODEL_PATH)

    predictions = model.predict(X_test)

    metrics = {
        "test_samples": len(X_test),
        "accuracy": round(
            accuracy_score(y_test, predictions), 4
        ),
        "phishing_precision": round(
            precision_score(
                y_test,
                predictions,
                pos_label="phishing",
                zero_division=0,
            ),
            4,
        ),
        "phishing_recall": round(
            recall_score(
                y_test,
                predictions,
                pos_label="phishing",
                zero_division=0,
            ),
            4,
        ),
        "phishing_f1_score": round(
            f1_score(
                y_test,
                predictions,
                pos_label="phishing",
                zero_division=0,
            ),
            4,
        ),
    }

    report = classification_report(
        y_test,
        predictions,
        labels=LABELS,
        target_names=LABELS,
        output_dict=True,
        zero_division=0,
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=LABELS,
    )

    # Save metrics
    metrics_path = REPORT_DIR / "test_metrics.json"

    with open(metrics_path, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)

    # Save detailed classification report
    report_path = REPORT_DIR / "classification_report.csv"

    pd.DataFrame(report).transpose().to_csv(report_path)

    # Save confusion matrix values
    matrix_df = pd.DataFrame(
        matrix,
        index=["Actual Safe", "Actual Phishing"],
        columns=["Predicted Safe", "Predicted Phishing"],
    )

    matrix_path = REPORT_DIR / "confusion_matrix.csv"
    matrix_df.to_csv(matrix_path)

    # Generate confusion matrix visualisation
    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=["Safe", "Phishing"],
    )

    display.plot(
        cmap="Blues",
        values_format="d",
    )

    plt.title("PhishGuard - Test Set Confusion Matrix")
    plt.tight_layout()

    plot_path = REPORT_DIR / "confusion_matrix.png"
    plt.savefig(plot_path, dpi=300, bbox_inches="tight")
    plt.close()

    print("FINAL TEST RESULTS")
    print("==================")

    for metric, value in metrics.items():
        print(f"{metric}: {value}")

    print("\nCLASSIFICATION REPORT")
    print("=====================")
    print(
        classification_report(
            y_test,
            predictions,
            labels=LABELS,
            target_names=LABELS,
            zero_division=0,
        )
    )

    print("CONFUSION MATRIX")
    print("================")
    print(matrix_df)

    print("\nSaved evaluation files:")
    print(metrics_path)
    print(report_path)
    print(matrix_path)
    print(plot_path)


if __name__ == "__main__":
    evaluate_saved_model()

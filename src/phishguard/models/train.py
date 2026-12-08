
import json
from pathlib import Path

import joblib
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from src.phishguard.features.email_transformer import (
    build_feature_pipeline,
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]

TRAIN_PATH = PROJECT_ROOT / "data" / "processed" / "train.csv"
MODEL_DIR = PROJECT_ROOT / "artifacts" / "models"
REPORT_DIR = PROJECT_ROOT / "reports" / "generated"

RANDOM_STATE = 42


def load_training_data():
    if not TRAIN_PATH.exists():
        raise FileNotFoundError(
            f"Training dataset not found: {TRAIN_PATH}"
        )

    df = pd.read_csv(TRAIN_PATH)

    required_columns = {"email_text", "label"}

    if not required_columns.issubset(df.columns):
        raise ValueError(
            f"Dataset must contain columns: {required_columns}"
        )

    df = df.dropna(subset=["email_text", "label"]).copy()

    X = df[["email_text"]].astype(str)
    y = df["label"].astype(str)

    return X, y


def build_models():
    return {
        "Multinomial Naive Bayes": MultinomialNB(alpha=0.5),

        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=RANDOM_STATE,
        ),

        "Linear SVM": LinearSVC(
            class_weight="balanced",
            random_state=RANDOM_STATE,
            dual="auto",
        ),
    }


def build_classifier_pipeline(classifier):
    return Pipeline([
        ("features", build_feature_pipeline()),
        ("classifier", classifier),
    ])


def evaluate_model(model, X_val, y_val):
    predictions = model.predict(X_val)

    return {
        "accuracy": round(
            accuracy_score(y_val, predictions), 4
        ),
        "precision": round(
            precision_score(
                y_val,
                predictions,
                pos_label="phishing",
                zero_division=0,
            ),
            4,
        ),
        "recall": round(
            recall_score(
                y_val,
                predictions,
                pos_label="phishing",
                zero_division=0,
            ),
            4,
        ),
        "f1_score": round(
            f1_score(
                y_val,
                predictions,
                pos_label="phishing",
                zero_division=0,
            ),
            4,
        ),
    }


def train_and_compare():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    X, y = load_training_data()

    if set(y.unique()) != {"safe", "phishing"}:
        raise ValueError(
            "Training data must contain both safe and phishing labels."
        )

    X_train, X_val, y_train, y_val = train_test_split(
        X,
        y,
        test_size=0.15,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    print(f"Total training dataset: {len(X)}")
    print(f"Model training samples: {len(X_train)}")
    print(f"Validation samples: {len(X_val)}")
    print("\nTraining models...\n")

    results = []
    trained_models = {}

    for name, classifier in build_models().items():
        print(f"Training {name}...")

        pipeline = build_classifier_pipeline(classifier)

        pipeline.fit(X_train, y_train)

        metrics = evaluate_model(
            pipeline,
            X_val,
            y_val,
        )

        results.append({
            "model": name,
            **metrics,
        })

        trained_models[name] = pipeline

        print(
            f"Accuracy: {metrics['accuracy']:.4f} | "
            f"Precision: {metrics['precision']:.4f} | "
            f"Recall: {metrics['recall']:.4f} | "
            f"F1: {metrics['f1_score']:.4f}\n"
        )

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        by=["f1_score", "recall"],
        ascending=False,
    ).reset_index(drop=True)

    best_model_name = results_df.iloc[0]["model"]

    print(
        f"\nRetraining selected model on all {len(X)} training samples..."
    )

    best_model = build_classifier_pipeline(
        build_models()[best_model_name]
    )

    best_model.fit(X, y)

    model_path = MODEL_DIR / "phishguard_best_model.joblib"
    results_path = REPORT_DIR / "validation_results.csv"
    selection_path = REPORT_DIR / "model_selection.json"

    joblib.dump(best_model, model_path)

    results_df.to_csv(results_path, index=False)

    selection_info = {
        "selected_model": best_model_name,
        "selection_metric": "phishing class F1-score",
        "tie_breaker": "phishing class recall",
        "random_state": RANDOM_STATE,
        "validation_size": 0.15,
        "training_samples": len(X_train),
        "validation_samples": len(X_val),
    }

    with open(selection_path, "w", encoding="utf-8") as file:
        json.dump(selection_info, file, indent=4)

    print("\nMODEL COMPARISON")
    print("================")
    print(results_df.to_string(index=False))

    print(f"\nSelected model: {best_model_name}")
    print(f"Saved model: {model_path}")
    print(f"Saved comparison: {results_path}")


if __name__ == "__main__":
    train_and_compare()


from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split


PROJECT_ROOT = Path(__file__).resolve().parents[3]

INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "cleaned_emails.csv"
TRAIN_PATH = PROJECT_ROOT / "data" / "processed" / "train.csv"
TEST_PATH = PROJECT_ROOT / "data" / "processed" / "test.csv"

RANDOM_STATE = 42
TEST_SIZE = 0.20


def split_dataset() -> None:
    print("=" * 60)
    print("PHISHGUARD TRAIN-TEST SPLIT")
    print("=" * 60)

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Cleaned dataset not found: {INPUT_PATH}"
        )

    df = pd.read_csv(INPUT_PATH)

    required_columns = {"source_id", "email_text", "label"}
    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df.isna().any().any():
        raise ValueError("Dataset contains missing values.")

    if df["label"].nunique() != 2:
        raise ValueError("Expected exactly two classes.")

    # Split while preserving the original class proportions.
    train_df, test_df = train_test_split(
        df,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=df["label"],
    )

    TRAIN_PATH.parent.mkdir(parents=True, exist_ok=True)

    train_df.to_csv(TRAIN_PATH, index=False, encoding="utf-8")
    test_df.to_csv(TEST_PATH, index=False, encoding="utf-8")

    print(f"\nTotal records: {len(df):,}")
    print(f"Training records: {len(train_df):,}")
    print(f"Testing records: {len(test_df):,}")

    print("\nTRAINING LABEL DISTRIBUTION")
    print(train_df["label"].value_counts().to_string())

    print("\nTESTING LABEL DISTRIBUTION")
    print(test_df["label"].value_counts().to_string())

    print("\nSPLIT CONFIGURATION")
    print(f"Test size: {TEST_SIZE:.0%}")
    print(f"Random state: {RANDOM_STATE}")
    print("Stratification: Enabled")

    print("\nSaved files:")
    print(TRAIN_PATH)
    print(TEST_PATH)

    print("\nSPLIT COMPLETE")


if __name__ == "__main__":
    split_dataset()

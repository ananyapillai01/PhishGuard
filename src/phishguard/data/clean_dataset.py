
from pathlib import Path
import re

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[3]

RAW_DATASET = PROJECT_ROOT / "data" / "raw" / "Phishing_Email.csv"
OUTPUT_DATASET = PROJECT_ROOT / "data" / "processed" / "cleaned_emails.csv"

TEXT_COLUMN = "Email Text"
LABEL_COLUMN = "Email Type"
SOURCE_ID_COLUMN = "Unnamed: 0"

MAX_EMAIL_LENGTH = 50_000

LABEL_MAPPING = {
    "Safe Email": "safe",
    "Phishing Email": "phishing",
}


def normalize_text(text: str) -> str:
    """Normalize text for duplicate detection without changing stored emails."""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def clean_dataset() -> None:
    print("=" * 65)
    print("PHISHGUARD DATASET CLEANING")
    print("=" * 65)

    if not RAW_DATASET.exists():
        raise FileNotFoundError(
            f"Raw dataset not found: {RAW_DATASET}"
        )

    df = pd.read_csv(RAW_DATASET)

    initial_count = len(df)
    print(f"\nOriginal records: {initial_count:,}")

    # Keep the original source identifier for traceability.
    if SOURCE_ID_COLUMN in df.columns:
        df = df.rename(columns={SOURCE_ID_COLUMN: "source_id"})
    else:
        df["source_id"] = df.index

    # 1. Remove missing and blank email bodies.
    df = df.dropna(subset=[TEXT_COLUMN, LABEL_COLUMN]).copy()
    df[TEXT_COLUMN] = df[TEXT_COLUMN].astype(str).str.strip()

    df = df[df[TEXT_COLUMN] != ""].copy()
    after_missing = len(df)

    # 2. Normalize text for quality checks and duplicate detection.
    df["normalized_text"] = df[TEXT_COLUMN].apply(normalize_text)

    # Remove known placeholder records.
    placeholders = {"empty"}
    df = df[~df["normalized_text"].isin(placeholders)].copy()
    after_placeholders = len(df)

    # 3. Remove records belonging to conflicting-label groups.
    label_counts = df.groupby("normalized_text")[LABEL_COLUMN].nunique()
    conflicting_texts = label_counts[label_counts > 1].index

    conflicting_rows = df["normalized_text"].isin(conflicting_texts).sum()
    df = df[~df["normalized_text"].isin(conflicting_texts)].copy()
    after_conflicts = len(df)

    # 4. Remove unusually large email bodies.
    email_lengths = df[TEXT_COLUMN].str.len()
    oversized_rows = (email_lengths > MAX_EMAIL_LENGTH).sum()

    df = df[email_lengths <= MAX_EMAIL_LENGTH].copy()
    after_length_filter = len(df)

    # 5. Remove duplicate normalized email texts.
    duplicate_rows = df["normalized_text"].duplicated().sum()
    df = df.drop_duplicates(
        subset=["normalized_text"],
        keep="first"
    ).copy()
    after_deduplication = len(df)

    # 6. Convert labels into consistent values.
    unexpected_labels = set(df[LABEL_COLUMN].unique()) - set(LABEL_MAPPING)

    if unexpected_labels:
        raise ValueError(
            f"Unexpected labels found: {unexpected_labels}"
        )

    df["label"] = df[LABEL_COLUMN].map(LABEL_MAPPING)

    # Keep only the fields needed for training and traceability.
    cleaned = df[
        ["source_id", TEXT_COLUMN, "label"]
    ].rename(columns={TEXT_COLUMN: "email_text"})

    cleaned = cleaned.reset_index(drop=True)

    OUTPUT_DATASET.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(OUTPUT_DATASET, index=False, encoding="utf-8")

    # 7. Print cleaning summary.
    print("\nCLEANING SUMMARY")
    print("-" * 45)
    print(f"Original records:                  {initial_count:,}")
    print(f"After missing/blank removal:       {after_missing:,}")
    print(f"After placeholder removal:         {after_placeholders:,}")
    print(f"After conflicting-label removal:   {after_conflicts:,}")
    print(f"After length filtering:            {after_length_filter:,}")
    print(f"After duplicate removal:           {after_deduplication:,}")

    print("\nREMOVAL COUNTS")
    print("-" * 45)
    print(f"Missing/blank records:              {initial_count - after_missing:,}")
    print(f"Placeholder records:                {after_missing - after_placeholders:,}")
    print(f"Conflicting-label records:          {conflicting_rows:,}")
    print(f"Overlength records:                 {oversized_rows:,}")
    print(f"Duplicate records:                  {duplicate_rows:,}")

    print("\nFINAL LABEL DISTRIBUTION")
    print("-" * 45)
    print(cleaned["label"].value_counts().to_string())

    print("\nFINAL DATASET CHECKS")
    print("-" * 45)
    print(f"Remaining missing values: {cleaned.isna().sum().sum()}")
    print(
        "Remaining duplicate emails: "
        f"{cleaned['email_text'].apply(normalize_text).duplicated().sum()}"
    )
    print(
        f"Maximum email length: {cleaned['email_text'].str.len().max():,}"
    )

    print(f"\nSaved cleaned dataset to:\n{OUTPUT_DATASET}")
    print("\nCLEANING COMPLETE")


if __name__ == "__main__":
    clean_dataset()

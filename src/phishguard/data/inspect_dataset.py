
from pathlib import Path
import re

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATASET_PATH = PROJECT_ROOT / "data" / "raw" / "Phishing_Email.csv"

TEXT_COLUMN = "Email Text"
LABEL_COLUMN = "Email Type"

URL_PATTERN = re.compile(
    r"https?://[^\s<>\"]+|www\.[^\s<>\"]+",
    re.IGNORECASE,
)


def normalize_text(value):
    """Normalize email text for duplicate detection."""
    if pd.isna(value):
        return ""

    return " ".join(str(value).lower().split())


def count_urls(value):
    """Count URLs found in an email."""
    if pd.isna(value):
        return 0

    return len(URL_PATTERN.findall(str(value)))


def inspect_dataset():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    print("=" * 65)
    print("PHISHGUARD DATASET INSPECTION")
    print("=" * 65)

    df = pd.read_csv(DATASET_PATH, low_memory=False)

    print("\n1. DATASET OVERVIEW")
    print("-" * 40)
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Column names: {list(df.columns)}")

    missing_columns = [
        column
        for column in [TEXT_COLUMN, LABEL_COLUMN]
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Required columns missing: {missing_columns}"
        )

    print("\n2. DATA TYPES")
    print("-" * 40)
    print(df.dtypes.to_string())

    print("\n3. LABEL DISTRIBUTION")
    print("-" * 40)

    label_counts = df[LABEL_COLUMN].value_counts(
        dropna=False
    )

    print(label_counts.to_string())

    print("\nLabel percentages:")
    print(
        (
            df[LABEL_COLUMN]
            .value_counts(normalize=True, dropna=False)
            .mul(100)
            .round(2)
            .astype(str)
            + "%"
        ).to_string()
    )

    print("\n4. MISSING AND EMPTY VALUES")
    print("-" * 40)

    print(f"Missing email text: {df[TEXT_COLUMN].isna().sum():,}")
    print(f"Missing labels: {df[LABEL_COLUMN].isna().sum():,}")

    empty_text = (
        df[TEXT_COLUMN]
        .fillna("")
        .astype(str)
        .str.strip()
        .eq("")
    )

    print(f"Empty email text: {empty_text.sum():,}")

    print("\n5. DUPLICATE ANALYSIS")
    print("-" * 40)

    exact_duplicates = df.duplicated(
        subset=[TEXT_COLUMN, LABEL_COLUMN]
    ).sum()

    normalized_text = df[TEXT_COLUMN].apply(normalize_text)

    normalized_duplicates = normalized_text.duplicated().sum()

    print(f"Exact duplicate email-label rows: {exact_duplicates:,}")
    print(f"Duplicate normalized email texts: {normalized_duplicates:,}")

    conflicting_labels = (
        pd.DataFrame({
            "normalized_text": normalized_text,
            "label": df[LABEL_COLUMN],
        })
        .dropna(subset=["label"])
        .groupby("normalized_text")["label"]
        .nunique()
    )

    conflicting_count = (conflicting_labels > 1).sum()

    print(
        "Emails with conflicting labels after normalization: "
        f"{conflicting_count:,}"
    )

    print("\n6. URL ANALYSIS")
    print("-" * 40)

    url_counts = df[TEXT_COLUMN].apply(count_urls)

    print(f"Emails containing at least one URL: {(url_counts > 0).sum():,}")
    print(f"Total URLs detected: {url_counts.sum():,}")
    print(f"Maximum URLs in one email: {url_counts.max():,}")
    print(f"Average URLs per email: {url_counts.mean():.3f}")

    url_summary = pd.DataFrame({
        "label": df[LABEL_COLUMN],
        "url_count": url_counts,
    })

    print("\nURL statistics by label:")
    print(
        url_summary.groupby("label")["url_count"]
        .agg(["count", "mean", "median", "max"])
        .round(2)
        .to_string()
    )

    print("\n7. EMAIL LENGTH ANALYSIS")
    print("-" * 40)

    email_lengths = df[TEXT_COLUMN].fillna("").astype(str).str.len()

    print(f"Average email length: {email_lengths.mean():.1f} characters")
    print(f"Median email length: {email_lengths.median():.1f} characters")
    print(f"Shortest email: {email_lengths.min():,} characters")
    print(f"Longest email: {email_lengths.max():,} characters")

    print("\n8. DATA QUALITY FLAGS")
    print("-" * 40)

    expected_labels = {
        "Safe Email",
        "Phishing Email",
    }

    actual_labels = set(
        df[LABEL_COLUMN].dropna().astype(str).unique()
    )

    unexpected_labels = actual_labels - expected_labels

    print(f"Unexpected labels: {unexpected_labels or 'None'}")
    print(
        "Rows with missing email text or labels: "
        f"{(df[TEXT_COLUMN].isna() | df[LABEL_COLUMN].isna()).sum():,}"
    )

    print("\n" + "=" * 65)
    print("INSPECTION COMPLETE")
    print("=" * 65)


if __name__ == "__main__":
    inspect_dataset()

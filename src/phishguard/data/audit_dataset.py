
from pathlib import Path
import re

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATASET_PATH = PROJECT_ROOT / "data" / "raw" / "Phishing_Email.csv"

TEXT_COLUMN = "Email Text"
LABEL_COLUMN = "Email Type"
SOURCE_ID_COLUMN = "Unnamed: 0"

URL_PATTERN = re.compile(
    r"https?://[^\s<>\"']+|www\.[^\s<>\"']+",
    re.IGNORECASE,
)


def normalize_text(value):
    if pd.isna(value):
        return ""
    return " ".join(str(value).lower().split())


def count_urls(value):
    if pd.isna(value):
        return 0
    return len(URL_PATTERN.findall(str(value)))



def display_rows(df, indices, lengths, url_counts, limit=10):
    """Display a limited number of metadata-only records."""
    indices = list(indices)[:limit]

    if not indices:
        print("No records to display.")
        return

    columns = []

    if SOURCE_ID_COLUMN in df.columns:
        columns.append(SOURCE_ID_COLUMN)

    columns.append(LABEL_COLUMN)

    result = df.loc[indices, columns].copy()
    result.insert(0, "CSV row (0-based)", indices)
    result["Email length"] = lengths.loc[indices]
    result["URL count"] = url_counts.loc[indices]

    print(result.to_string(index=False))

    if len(indices) == limit:
        print(f"Showing at most {limit} records.")


def audit_dataset():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(DATASET_PATH)

    df = pd.read_csv(DATASET_PATH, low_memory=False)

    required = [TEXT_COLUMN, LABEL_COLUMN]
    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    lengths = df[TEXT_COLUMN].fillna("").astype(str).str.len()
    url_counts = df[TEXT_COLUMN].apply(count_urls)
    normalized = df[TEXT_COLUMN].apply(normalize_text)

    print("=" * 65)
    print("PHISHGUARD DATASET ANOMALY AUDIT")
    print("=" * 65)


    # 1. Duplicate groups
    print("\n1. NORMALIZED DUPLICATE GROUPS")
    print("-" * 45)

    nonempty = normalized[normalized != ""]
    frequencies = nonempty.value_counts()
    duplicate_groups = frequencies[frequencies > 1]

    print(f"Unique duplicate groups: {len(duplicate_groups):,}")
    print(
        "Repeated occurrences beyond first copy: "
        f"{(duplicate_groups - 1).sum():,}"
    )
    print(
        "Largest duplicate group size: "
        f"{duplicate_groups.max() if len(duplicate_groups) else 0:,}"
    )
    print("\nLargest 5 duplicate groups (occurrence counts):")
    print(duplicate_groups.head(5).values)


    # 2. Conflicting labels
    print("\n2. CONFLICTING LABEL RECORDS")
    print("-" * 45)

    label_data = pd.DataFrame({
        "normalized_text": normalized,
        "label": df[LABEL_COLUMN],
    })

    label_data = label_data[
        (label_data["normalized_text"] != "")
        & label_data["label"].notna()
    ]

    conflicting_texts = (
        label_data.groupby("normalized_text")["label"]
        .nunique()
    )
    conflicting_texts = conflicting_texts[
        conflicting_texts > 1
    ].index

    conflicting_indices = df.index[
        normalized.isin(conflicting_texts)
    ].tolist()

    print(f"Conflicting email groups: {len(conflicting_texts):,}")
    print(f"Rows involved: {len(conflicting_indices):,}")

    if conflicting_indices:
        display_rows(
            df,
            conflicting_indices,
            lengths,
            url_counts,
        )
    else:
        print("No conflicting records found.")

    # Length distribution
    print("\nEMAIL LENGTH DISTRIBUTION")
    print("-" * 45)

    valid_lengths = lengths[normalized != ""]

    print(valid_lengths.describe(
        percentiles=[0.50, 0.75, 0.90, 0.95, 0.99, 0.999]
    ).to_string())

    print("\nRecords exceeding selected lengths:")
    for limit in [10_000, 50_000, 100_000, 500_000, 1_000_000]:
        print(
            f"Above {limit:,} characters: "
            f"{(valid_lengths > limit).sum():,}"
        )

    # 3. Longest emails
    print("\n3. TOP 10 LONGEST EMAILS")
    print("-" * 45)

    longest_indices = lengths.nlargest(10).index.tolist()

    display_rows(
        df,
        longest_indices,
        lengths,
        url_counts,
    )

    # 4. Highest URL counts
    print("\n4. TOP 10 EMAILS BY URL COUNT")
    print("-" * 45)

    url_indices = url_counts.nlargest(10).index.tolist()

    display_rows(
        df,
        url_indices,
        lengths,
        url_counts,
    )

    # 5. Extreme-record relationship
    print("\n5. EXTREME RECORD CHECK")
    print("-" * 45)

    longest_index = lengths.idxmax()
    max_url_index = url_counts.idxmax()

    print(f"Longest email row: {longest_index}")
    print(f"Longest email length: {lengths.loc[longest_index]:,}")
    print(f"URLs in longest email: {url_counts.loc[longest_index]:,}")

    print(f"Maximum URL-count row: {max_url_index}")
    print(f"Maximum URL count: {url_counts.loc[max_url_index]:,}")
    print(f"Length of maximum-URL email: {lengths.loc[max_url_index]:,}")

    print(
        "Same row is responsible for both extremes: "
        f"{longest_index == max_url_index}"
    )

    print("\n" + "=" * 65)
    print("AUDIT COMPLETE")
    print("=" * 65)


if __name__ == "__main__":
    audit_dataset()

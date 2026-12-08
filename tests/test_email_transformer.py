
import numpy as np
import pandas as pd

from scipy.sparse import issparse

from src.phishguard.features.email_transformer import (
    build_feature_pipeline,
)


def sample_emails():
    return pd.DataFrame({
        "email_text": [
            "URGENT: Verify your account password at http://192.168.1.10/login",
            "Your invoice payment is ready. Please review the attached document.",
            "Your account has been suspended. Login immediately at https://bit.ly/example",
            "Hello, the team meeting is scheduled for tomorrow morning.",
            "Confirm your bank account details immediately.",
            "Thank you for attending our meeting yesterday.",
        ]
    })


def test_feature_pipeline_fits_and_transforms():
    X = sample_emails()
    pipeline = build_feature_pipeline()

    result = pipeline.fit_transform(X)

    assert result.shape[0] == len(X)
    assert result.shape[1] > 0


def test_feature_pipeline_returns_numeric_features():
    X = sample_emails()
    pipeline = build_feature_pipeline()

    result = pipeline.fit_transform(X)

    assert np.isfinite(result.data).all()


def test_feature_pipeline_supports_transform_after_fit():
    X = sample_emails()
    pipeline = build_feature_pipeline()

    pipeline.fit(X)

    result = pipeline.transform(X.iloc[:2])

    assert result.shape[0] == 2



def test_feature_pipeline_handles_empty_email():
    X = pd.DataFrame({
        "email_text": [
            "",
            "Hello there",
            "Hello again",
            " ",
        ]
    })

    pipeline = build_feature_pipeline()
    result = pipeline.fit_transform(X)

    assert result.shape[0] == 4
    assert result.shape[1] > 0


def test_feature_pipeline_preserves_sparse_output():
    X = sample_emails()
    pipeline = build_feature_pipeline()

    result = pipeline.fit_transform(X)

    assert issparse(result)

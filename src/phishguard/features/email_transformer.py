
import numpy as np
import pandas as pd

from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.preprocessing import MaxAbsScaler

from src.phishguard.features.url_features import extract_features


class EmailNumericalFeatures(BaseEstimator, TransformerMixin):
    def __init__(self):
        self.scaler = MaxAbsScaler()

    def fit(self, X, y=None):
        features = extract_features(X["email_text"])
        self.scaler.fit(features)
        return self

    def transform(self, X):
        features = extract_features(X["email_text"])
        return self.scaler.transform(features)


class PipelineTextFeatures(BaseEstimator, TransformerMixin):
    def __init__(self, vectorizer):
        self.vectorizer = vectorizer

    def fit(self, X, y=None):
        self.vectorizer.fit(
            X["email_text"].fillna("").astype(str)
        )
        return self

    def transform(self, X):
        return self.vectorizer.transform(
            X["email_text"].fillna("").astype(str)
        )


def build_feature_pipeline() -> FeatureUnion:
    text_pipeline = TfidfVectorizer(
        lowercase=True,
        strip_accents="unicode",
        stop_words="english",
        ngram_range=(1, 2),
        max_features=30_000,
        min_df=2,
        sublinear_tf=True,
        dtype=np.float64,
    )

    return FeatureUnion([
        ("text", PipelineTextFeatures(text_pipeline)),
        ("numerical", EmailNumericalFeatures()),
    ])


from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from src.phishguard.features.url_features import (
    extract_email_features,
    inspect_urls,
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = (
    PROJECT_ROOT
    / "artifacts"
    / "models"
    / "phishguard_best_model.joblib"
)

MAX_EMAIL_LENGTH = 50_000


app = FastAPI(
    title="PhishGuard API",
    description=(
        "Machine-learning-based email classification "
        "using text and URL features."
    ),
    version="1.0.0",
)


class EmailRequest(BaseModel):
    email_text: str = Field(
        min_length=1,
        max_length=MAX_EMAIL_LENGTH,
        description="Email body to analyze.",
    )

    @field_validator("email_text")
    @classmethod
    def validate_email_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Email text cannot be empty or whitespace.")

        return value


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


def generate_indicators(features: dict) -> list[dict]:
    indicators = []

    indicator_rules = [
        (
            "ip_url_count",
            "IP-address URL detected",
            "One or more URLs use an IP address as the host.",
        ),
        (
            "shortener_url_count",
            "URL shortener detected",
            "One or more URLs use a recognised URL-shortening domain.",
        ),
        (
            "non_https_url_count",
            "Non-HTTPS URL detected",
            "One or more extracted URLs do not use HTTPS.",
        ),
        (
            "urgency_keyword_count",
            "Urgency-related language",
            "The email contains configured urgency-related phrases.",
        ),
        (
            "credential_keyword_count",
            "Credential-related language",
            "The email contains configured login or credential phrases.",
        ),
        (
            "payment_keyword_count",
            "Payment-related language",
            "The email contains configured payment-related phrases.",
        ),
        (
            "html_form_count",
            "HTML form detected",
            "The email body contains an HTML form element.",
        ),
        (
            "html_password_field_count",
            "HTML password field detected",
            "The email body contains an HTML password input field.",
        ),
    ]

    for key, title, description in indicator_rules:
        count = int(features.get(key, 0))

        if count > 0:
            indicators.append({
                "code": key,
                "title": title,
                "description": description,
                "count": count,
            })

    if not indicators:
        indicators.append({
            "code": "no_configured_indicators",
            "title": "No configured indicators detected",
            "description": (
                "None of the configured URL, language, or HTML "
                "indicators were detected. This does not guarantee "
                "that the email is safe."
            ),
            "count": 0,
        })

    return indicators


@app.get("/api/health")
def health_check():
    try:
        load_model()

        return {
            "status": "healthy",
            "model_loaded": True,
        }

    except FileNotFoundError:
        return {
            "status": "unavailable",
            "model_loaded": False,
            "message": "Trained model file was not found.",
        }


@app.post("/api/analyze")
def analyze_email(request: EmailRequest):
    try:
        model = load_model()

    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="The trained model is currently unavailable.",
        )

    email_df = pd.DataFrame({
        "email_text": [request.email_text]
    })

    try:
        prediction = model.predict(email_df)[0]

        probabilities = model.predict_proba(email_df)[0]
        classes = list(model.classes_)

        phishing_index = classes.index("phishing")
        phishing_score = float(
            probabilities[phishing_index]
        )

        features = extract_email_features(
            request.email_text
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Email analysis failed.",
        )

    return {
        "prediction": (
            "Phishing" if prediction == "phishing" else "Safe"
        ),
        "phishing_score": round(phishing_score, 4),
        "phishing_score_percent": round(
            phishing_score * 100, 2
        ),
        "score_note": (
            "Model-estimated score, not a calibrated probability "
            "or guarantee of malicious activity."
        ),
                "indicators": generate_indicators(features),
        "feature_summary": {
            "email_length": features["email_length"],
            "word_count": features["word_count"],
            "url_count": features["url_count"],
            "unique_host_count": features["unique_host_count"],
        },
        "url_inspection": inspect_urls(request.email_text),
    }

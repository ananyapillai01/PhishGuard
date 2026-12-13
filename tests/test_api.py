from fastapi.testclient import TestClient

from src.phishguard.api import main as api_module
from src.phishguard.api.main import app

client = TestClient(app)


SUSPICIOUS_EMAIL = (
    "URGENT! Your bank account has been suspended. "
    "Verify your password immediately at "
    "http://192.168.1.10/login to restore access."
)


def test_health_endpoint():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["model_loaded"] is True


def test_analyze_email_returns_valid_prediction():
    response = client.post(
        "/api/analyze",
        json={"email_text": SUSPICIOUS_EMAIL},
    )

    assert response.status_code == 200

    result = response.json()

    assert result["prediction"] in {"Phishing", "Safe"}
    assert 0 <= result["phishing_score"] <= 1
    assert 0 <= result["phishing_score_percent"] <= 100


def test_analysis_response_contains_required_fields():
    response = client.post(
        "/api/analyze",
        json={"email_text": SUSPICIOUS_EMAIL},
    )

    result = response.json()

    assert "prediction" in result
    assert "phishing_score" in result
    assert "score_note" in result
    assert "indicators" in result
    assert "feature_summary" in result


def test_analysis_detects_ip_url_indicator():
    response = client.post(
        "/api/analyze",
        json={"email_text": SUSPICIOUS_EMAIL},
    )

    result = response.json()

    indicator_codes = {
        indicator["code"]
        for indicator in result["indicators"]
    }

    assert "ip_url_count" in indicator_codes


def test_analysis_detects_urgency_indicator():
    response = client.post(
        "/api/analyze",
        json={"email_text": SUSPICIOUS_EMAIL},
    )

    result = response.json()

    indicator_codes = {
        indicator["code"]
        for indicator in result["indicators"]
    }

    assert "urgency_keyword_count" in indicator_codes


def test_analysis_includes_feature_summary():
    response = client.post(
        "/api/analyze",
        json={"email_text": SUSPICIOUS_EMAIL},
    )

    summary = response.json()["feature_summary"]

    assert summary["email_length"] > 0
    assert summary["word_count"] > 0
    assert summary["url_count"] == 1
    assert summary["unique_host_count"] == 1


def test_analysis_response_contains_url_inspection():
    response = client.post(
        "/api/analyze",
        json={"email_text": SUSPICIOUS_EMAIL},
    )

    assert response.status_code == 200

    result = response.json()
    url_inspection = result["url_inspection"]

    assert len(url_inspection) == 1
    assert url_inspection[0]["url"] == "http://192.168.1.10/login"
    assert url_inspection[0]["hostname"] == "192.168.1.10"
    assert url_inspection[0]["is_ip_address"] is True
    assert url_inspection[0]["uses_https"] is False


def test_analysis_returns_empty_url_inspection_without_urls():
    response = client.post(
        "/api/analyze",
        json={"email_text": "Hello, this is a normal email."},
    )

    assert response.status_code == 200
    assert response.json()["url_inspection"] == []


def test_api_does_not_return_submitted_email():
    response = client.post(
        "/api/analyze",
        json={"email_text": SUSPICIOUS_EMAIL},
    )

    result = response.json()

    assert "email_text" not in result
    assert SUSPICIOUS_EMAIL not in str(result)


def test_empty_email_is_rejected():
    response = client.post(
        "/api/analyze",
        json={"email_text": ""},
    )

    assert response.status_code == 422


def test_whitespace_only_email_is_rejected():
    response = client.post(
        "/api/analyze",
        json={"email_text": "     "},
    )

    assert response.status_code == 422


def test_oversized_email_is_rejected():
    response = client.post(
        "/api/analyze",
        json={"email_text": "A" * 50_001},
    )

    assert response.status_code == 422


def test_missing_email_text_is_rejected():
    response = client.post(
        "/api/analyze",
        json={},
    )

    assert response.status_code == 422

def test_null_email_text_is_rejected():
    response = client.post(
        "/api/analyze",
        json={"email_text": None},
    )

    assert response.status_code == 422


def test_non_string_email_text_is_rejected():
    response = client.post(
        "/api/analyze",
        json={"email_text": 123},
    )

    assert response.status_code == 422


def test_maximum_length_email_is_accepted():
    response = client.post(
        "/api/analyze",
        json={"email_text": "A" * 50_000},
    )

    assert response.status_code == 200
    assert response.json()["feature_summary"]["email_length"] == 50_000

def test_model_performance_endpoint_returns_generated_reports():
    response = client.get("/api/model-performance")

    assert response.status_code == 200

    result = response.json()

    assert "validation_results" in result
    assert "model_selection" in result
    assert "test_metrics" in result
    assert "confusion_matrix" in result

    assert len(result["validation_results"]) == 3

    assert (
        result["model_selection"]["selected_model"]
        == "Logistic Regression"
    )

    assert result["test_metrics"]["test_samples"] == 3498

    assert result["confusion_matrix"]["values"] == [
        [2148, 43],
        [18, 1289],
    ]


def test_model_performance_endpoint_handles_missing_reports(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(
        api_module,
        "REPORT_DIR",
        tmp_path,
    )

    response = client.get("/api/model-performance")

    assert response.status_code == 503
    assert "reports are unavailable" in response.json()["detail"]
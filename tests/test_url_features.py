
import pandas as pd

from src.phishguard.features.url_features import (
    extract_email_features,
    extract_features,
    extract_urls,
    get_url_host,
    is_ip_address,
)


def test_extract_single_url():
    urls = extract_urls(
        "Visit https://example.com/login for details."
    )
    assert len(urls) == 1
    assert "https://example.com/login" in urls[0]


def test_extract_multiple_urls():
    urls = extract_urls(
        "Visit https://example.com and http://test.org"
    )
    assert len(urls) == 2


def test_extract_url_with_trailing_punctuation():
    urls = extract_urls(
        "Visit https://example.com/login."
    )
    assert urls == ["https://example.com/login"]


def test_no_urls():
    assert extract_urls("This is a normal email.") == []


def test_extract_hostname():
    assert get_url_host("https://example.com/login") == "example.com"


def test_extract_hostname_without_scheme():
    assert get_url_host("www.example.com") == "www.example.com"


def test_detect_ipv4_address():
    assert is_ip_address("192.168.1.1") is True


def test_detect_ipv6_address():
    assert is_ip_address("2001:db8::1") is True


def test_normal_hostname_is_not_ip():
    assert is_ip_address("example.com") is False


def test_ip_url_count():
    features = extract_email_features(
        "Login at http://192.168.1.10/login"
    )
    assert features["ip_url_count"] == 1


def test_url_shortener_detection():
    features = extract_email_features(
        "Click https://bit.ly/example"
    )
    assert features["shortener_url_count"] == 1


def test_non_https_url_detection():
    features = extract_email_features(
        "Visit http://example.com"
    )
    assert features["non_https_url_count"] == 1
    assert features["https_url_ratio"] == 0.0


def test_https_url_ratio():
    features = extract_email_features(
        "Visit https://example.com and http://test.org"
    )
    assert features["https_url_ratio"] == 0.5


def test_urgency_keyword_detection():
    features = extract_email_features(
        "URGENT! Your account is suspended. Verify now."
    )
    assert features["urgency_keyword_count"] >= 2


def test_credential_keyword_detection():
    features = extract_email_features(
        "Verify your account password and login credentials."
    )
    assert features["credential_keyword_count"] > 0


def test_payment_keyword_detection():
    features = extract_email_features(
        "Your invoice payment is pending."
    )
    assert features["payment_keyword_count"] > 0


def test_empty_email():
    features = extract_email_features("")
    assert features["email_length"] == 0
    assert features["word_count"] == 0
    assert features["url_count"] == 0
    assert features["uppercase_ratio"] == 0.0


def test_uppercase_ratio():
    features = extract_email_features("HELLO World")
    assert 0 < features["uppercase_ratio"] < 1


def test_html_form_detection():
    features = extract_email_features(
        '<form action="/login"><input type="text"></form>'
    )
    assert features["html_form_count"] == 1


def test_html_password_field_detection():
    features = extract_email_features(
        '<input type="password" name="pass">'
    )
    assert features["html_password_field_count"] == 1


def test_dataframe_feature_extraction():
    emails = pd.Series([
        "Visit https://example.com",
        "No links here.",
    ])

    result = extract_features(emails)

    assert len(result) == 2
    assert "url_count" in result.columns
    assert result.iloc[0]["url_count"] == 1
    assert result.iloc[1]["url_count"] == 0


def test_feature_extraction_handles_missing_values():
    emails = pd.Series(["Hello", None])

    result = extract_features(emails)

    assert len(result) == 2
    assert result.iloc[1]["email_length"] == 0


def test_feature_values_are_numeric():
    features = extract_email_features(
        "URGENT! Visit http://example.com"
    )

    assert all(
        isinstance(value, (int, float))
        for value in features.values()
    )

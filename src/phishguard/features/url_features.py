
import ipaddress
import re
from urllib.parse import urlparse

import pandas as pd


URL_PATTERN = re.compile(
    r"""https?://[^\s<>"'{}|\\^`\[\]]+|www\.[^\s<>"'{}|\\^`\[\]]+""",
    re.IGNORECASE,
)

URL_TRAILING_CHARACTERS = ".,;:!?)]}"

SHORTENER_DOMAINS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "ow.ly",
    "is.gd",
    "buff.ly",
    "cutt.ly",
    "rb.gy",
    "shorturl.at",
}

URGENCY_KEYWORDS = [
    "urgent",
    "immediately",
    "action required",
    "account suspended",
    "limited time",
    "expires",
    "verify now",
    "act now",
    "within 24 hours",
]

CREDENTIAL_KEYWORDS = [
    "password",
    "login",
    "log in",
    "sign in",
    "username",
    "credentials",
    "one-time password",
    "otp",
    "verify your account",
]

PAYMENT_KEYWORDS = [
    "payment",
    "invoice",
    "bank account",
    "wire transfer",
    "gift card",
    "credit card",
    "billing",
    "refund",
]


def extract_urls(email_text: str) -> list[str]:
    """Extract URLs and remove common trailing punctuation."""
    matches = URL_PATTERN.findall(email_text)

    return [
        url.rstrip(URL_TRAILING_CHARACTERS)
        for url in matches
        if url.rstrip(URL_TRAILING_CHARACTERS)
    ]


def get_url_host(url: str) -> str | None:
    """Extract a hostname from a URL."""
    candidate = url if "://" in url else f"http://{url}"

    try:
        hostname = urlparse(candidate).hostname
        return hostname.lower() if hostname else None
    except ValueError:
        return None


def is_ip_address(hostname: str | None) -> bool:
    """Check whether a hostname is an IPv4 or IPv6 address."""
    if not hostname:
        return False

    try:
        ipaddress.ip_address(hostname)
        return True
    except ValueError:
        return False


def count_keyword_matches(text: str, keywords: list[str]) -> int:
    """Count occurrences of configured phrases."""
    return sum(text.count(keyword) for keyword in keywords)


def extract_email_features(email_text: str) -> dict:
    """Extract explainable URL, language, and structure features."""
    text = str(email_text) if email_text is not None else ""
    lower_text = text.lower()

    urls = extract_urls(text)
    hosts = [get_url_host(url) for url in urls]
    valid_hosts = [host for host in hosts if host]

    ip_url_count = sum(is_ip_address(host) for host in valid_hosts)

    shortener_count = sum(
        host in SHORTENER_DOMAINS
        for host in valid_hosts
    )

    non_https_count = sum(
        not url.lower().startswith("https://")
        for url in urls
    )

    at_symbol_count = sum("@" in url for url in urls)

    hyphenated_host_count = sum(
        "-" in host for host in valid_hosts
    )

    alphabetic_characters = [
        char for char in text if char.isalpha()
    ]

    uppercase_ratio = (
        sum(char.isupper() for char in alphabetic_characters)
        / len(alphabetic_characters)
        if alphabetic_characters
        else 0.0
    )

    url_lengths = [len(url) for url in urls]

    return {
        "email_length": len(text),
        "word_count": len(text.split()),
        "url_count": len(urls),
        "unique_host_count": len(set(valid_hosts)),
        "ip_url_count": ip_url_count,
        "shortener_url_count": shortener_count,
        "non_https_url_count": non_https_count,
        "url_at_symbol_count": at_symbol_count,
        "hyphenated_host_count": hyphenated_host_count,
        "https_url_ratio": (
            (len(urls) - non_https_count) / len(urls)
            if urls else 0.0
        ),
        "average_url_length": (
            sum(url_lengths) / len(url_lengths)
            if url_lengths else 0.0
        ),
        "maximum_url_length": max(url_lengths, default=0),
        "exclamation_count": text.count("!"),
        "uppercase_ratio": uppercase_ratio,
        "urgency_keyword_count": count_keyword_matches(
            lower_text, URGENCY_KEYWORDS
        ),
        "credential_keyword_count": count_keyword_matches(
            lower_text, CREDENTIAL_KEYWORDS
        ),
        "payment_keyword_count": count_keyword_matches(
            lower_text, PAYMENT_KEYWORDS
        ),
        "html_form_count": len(
            re.findall(r"<form\b", lower_text)
        ),
        "html_password_field_count": len(
            re.findall(
                r"""<input\b[^>]*type\s*=\s*["']?password""",
                lower_text,
            )
        ),
    }


def extract_features(emails: pd.Series) -> pd.DataFrame:
    """Convert a series of email bodies into numerical features."""
    feature_rows = [
        extract_email_features(email)
        for email in emails.fillna("")
    ]

    return pd.DataFrame(
        feature_rows,
        index=emails.index,
    )

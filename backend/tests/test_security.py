"""
CrawlMind AI - Security Test Suite
Verifies SSRF blocking, private IP defense, and URL normalization.
"""

from app.core.security import is_safe_url, normalize_url


def test_ssrf_blocking_localhost():
    safe, reason = is_safe_url("http://localhost:8000/sensitive")
    assert not safe
    assert "blocked" in reason.lower() or "prohibited" in reason.lower()


def test_ssrf_blocking_loopback_ip():
    safe, reason = is_safe_url("http://127.0.0.1/admin")
    assert not safe
    assert "prohibited" in reason.lower() or "blocked" in reason.lower()


def test_ssrf_blocking_private_ip():
    safe, reason = is_safe_url("http://192.168.1.100/router")
    assert not safe
    assert "prohibited" in reason.lower()


def test_disallowed_schemes():
    safe, reason = is_safe_url("file:///etc/passwd")
    assert not safe
    assert "disallowed scheme" in reason.lower()


def test_allowed_public_url():
    safe, reason = is_safe_url("https://example.com/articles/renewable-energy")
    assert safe


def test_url_normalization():
    raw = "HTTPS://Example.COM:443/research//topic/?utm_source=google&b=2&a=1#heading"
    normalized = normalize_url(raw)
    assert normalized == "https://example.com/research/topic/?a=1&b=2"

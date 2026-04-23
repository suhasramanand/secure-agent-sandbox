import re

from agent_io_scrubber.scrub import scrub_text


def test_scrubs_email_and_ssn() -> None:
    raw = "Contact alice@example.com or SSN 123-45-6789 for help."
    out, stats = scrub_text(raw)
    assert "alice@example.com" not in out
    assert "[REDACTED_EMAIL]" in out
    assert "[REDACTED_SSN]" in out
    assert stats.replacements >= 2


def test_scrubs_bearer_token() -> None:
    raw = "Authorization: Bearer abcdefghijklmnopqrstuvwxyz0123456789"
    out, _ = scrub_text(raw)
    assert "abcdefghijklmnopqrstuvwxyz0123456789" not in out
    assert "[REDACTED_TOKEN]" in out


def test_preserves_public_ip_when_private_redaction_on() -> None:
    raw = "Server at 203.0.113.44 is up."
    out, _ = scrub_text(raw)
    assert "203.0.113.44" in out


def test_redacts_private_ipv4() -> None:
    raw = "Jump host 10.0.0.5 and db 192.168.1.2"
    out, _ = scrub_text(raw)
    assert "10.0.0.5" not in out
    assert "192.168.1.2" not in out


def test_extra_patterns() -> None:
    pat = re.compile(r"SECRET_\w+")
    out, stats = scrub_text("Use SECRET_FOO here", extra_patterns=[(pat, "[REDACTED]")])
    assert "SECRET_FOO" not in out
    assert stats.replacements >= 1

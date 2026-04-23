from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class ScrubStats:
    replacements: int


_EMAIL = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    re.ASCII,
)
_PHONE_US = re.compile(
    r"\b(?:\+?1[-.\s]?)?(?:\(\s*\d{3}\s*\)|\d{3})[-.\s]?\d{3}[-.\s]?\d{4}\b"
)
_SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_CC = re.compile(r"\b(?:\d[ -]*?){13,16}\d\b")
_BEARER = re.compile(r"(?i)\b(bearer\s+)([a-z0-9._~+/=-]{20,})", re.ASCII)
_AWS_KEY = re.compile(r"\b(AKIA[0-9A-Z]{16})\b")
_IPV4_PRIVATE = re.compile(
    r"\b(10\.\d{1,3}\.\d{1,3}\.\d{1,3}|"
    r"172\.(?:1[6-9]|2\d|3[0-1])\.\d{1,3}\.\d{1,3}|"
    r"192\.168\.\d{1,3}\.\d{1,3})\b"
)


def scrub_text(
    text: str,
    *,
    redact_private_ips: bool = True,
    extra_patterns: Iterable[tuple[re.Pattern[str], str]] | None = None,
) -> tuple[str, ScrubStats]:
    """Redact common PII and high-risk secret patterns from agent-facing text."""
    count = 0
    out = text

    def apply(pat: re.Pattern[str], repl: str) -> None:
        nonlocal count, out
        count += len(pat.findall(out))
        out = pat.sub(repl, out)

    apply(_EMAIL, "[REDACTED_EMAIL]")
    apply(_PHONE_US, "[REDACTED_PHONE]")
    apply(_SSN, "[REDACTED_SSN]")
    apply(_CC, "[REDACTED_PAN]")
    apply(_BEARER, r"\1[REDACTED_TOKEN]")
    apply(_AWS_KEY, "[REDACTED_AWS_ACCESS_KEY]")
    if redact_private_ips:
        apply(_IPV4_PRIVATE, "[REDACTED_IPV4]")

    if extra_patterns:
        for pat, repl in extra_patterns:
            n = len(pat.findall(out))
            out = pat.sub(repl, out)
            count += n

    return out, ScrubStats(replacements=count)

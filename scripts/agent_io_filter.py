#!/usr/bin/env python3
"""Read UTF-8 text from stdin, scrub PII/secrets, write to stdout (for CI/agent wrappers)."""

from __future__ import annotations

import sys

from agent_io_scrubber.scrub import scrub_text


def main() -> int:
    data = sys.stdin.read()
    out, _ = scrub_text(data)
    sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

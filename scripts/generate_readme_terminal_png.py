#!/usr/bin/env python3
"""Render kubectl session output to a PNG asset for documentation."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# Default font search paths (macOS). Add Linux distribution paths as needed.
FONT_CANDIDATES = (
    Path("/System/Library/Fonts/Menlo.ttc"),
    Path("/System/Library/Fonts/Supplemental/Courier New.ttf"),
)


def _font(size: int) -> ImageFont.ImageFont:
    for p in FONT_CANDIDATES:
        if not p.exists():
            continue
        try:
            if p.suffix.lower() == ".ttc":
                return ImageFont.truetype(str(p), size, index=0)
            return ImageFont.truetype(str(p), size)
        except OSError:
            continue
    return ImageFont.load_default()


def _run(cmd: list[str]) -> str:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        sys.stderr.write(r.stderr or r.stdout or "command failed\n")
        raise SystemExit(r.returncode)
    return r.stdout.rstrip()


def main() -> int:
    lines = [
        "$ kind get clusters",
        _run(["kind", "get", "clusters"]),
        "",
        "$ kubectl get jobs,pods -n secure-agent-system -o wide",
        *_run(
            [
                "kubectl",
                "get",
                "jobs,pods",
                "-n",
                "secure-agent-system",
                "-o",
                "wide",
            ]
        ).splitlines(),
        "",
        "$ kubectl logs job/secure-agent-sandbox-template -n secure-agent-system",
        _run(
            [
                "kubectl",
                "logs",
                "job/secure-agent-sandbox-template",
                "-n",
                "secure-agent-system",
            ]
        ),
        "",
        "$ kubectl logs job/secure-agent-sandbox-test-b -n secure-agent-system",
        _run(
            [
                "kubectl",
                "logs",
                "job/secure-agent-sandbox-test-b",
                "-n",
                "secure-agent-system",
            ]
        ),
    ]

    bg = (30, 30, 30)
    fg = (220, 220, 220)
    accent = (180, 220, 140)
    pad = 24
    font = _font(15)

    def line_width(s: str) -> int:
        return int(font.getlength(s))

    w = max(line_width(s) for s in lines) + pad * 2
    line_h = font.size + 6
    h = pad * 2 + len(lines) * line_h

    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)
    y = pad
    for s in lines:
        color = accent if s.startswith("$ ") else fg
        draw.text((pad, y), s, fill=color, font=font)
        y += line_h

    out = Path(__file__).resolve().parent.parent / "docs" / "images" / "kind-live-test.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG", optimize=True)
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

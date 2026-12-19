#!/usr/bin/env python3
"""One reusable SVG per life_aspect (from chunks.json). No generative API."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHUNKS = ROOT / "data" / "segments" / "chunks.json"
OUT = ROOT / "assets" / "themes"

# Warm earth palette (cycled); not LLM art
PALETTE = [
    ("#2c1810", "#c4a574", "#f3e6d0"),
    ("#1a2a1f", "#7d9b76", "#e4efe0"),
    ("#1e2433", "#8fa3c4", "#e8eef8"),
    ("#2a1f18", "#d4a373", "#f7ead9"),
    ("#241828", "#b089b8", "#f3e8f5"),
    ("#182428", "#6aa3a8", "#e3f2f3"),
]


def svg(label: str, bg: str, accent: str, fg: str) -> str:
    short = label if len(label) <= 28 else label[:27] + "…"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="320" viewBox="0 0 800 320">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0.55"/>
    </linearGradient>
  </defs>
  <rect width="800" height="320" fill="url(#g)"/>
  <circle cx="680" cy="60" r="90" fill="{accent}" opacity="0.25"/>
  <circle cx="80" cy="260" r="120" fill="{fg}" opacity="0.08"/>
  <text x="40" y="170" fill="{fg}" font-family="Georgia, serif" font-size="28">{short}</text>
</svg>
"""


def main() -> int:
    data = json.loads(CHUNKS.read_text(encoding="utf-8"))
    aspects = {}
    for c in data["chunks"]:
        aspects[c["life_aspect"]] = c["life_aspect_label"]
    OUT.mkdir(parents=True, exist_ok=True)
    for i, (aspect, label) in enumerate(sorted(aspects.items())):
        bg, accent, fg = PALETTE[i % len(PALETTE)]
        (OUT / f"{aspect}.svg").write_text(svg(label, bg, accent, fg), encoding="utf-8")
    # shared background mark
    shared = ROOT / "assets" / "bg-scroll.svg"
    shared.write_text(
        svg("Bhagavad Gita", "#1a1410", "#c4a574", "#f7efe4"),
        encoding="utf-8",
    )
    print(f"Wrote {len(aspects)} theme SVGs + bg-scroll.svg")
    return 0


if __name__ == "__main__":
    sys.exit(main())

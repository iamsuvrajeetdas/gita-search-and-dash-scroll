#!/usr/bin/env python3
"""Split verses.json into contiguous chunks. Copy fields only; no new doctrine."""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSES_PATH = ROOT / "data" / "verses.json"
OUT_PATH = ROOT / "data" / "segments" / "chunks.json"
CHUNK_SIZE = 15  # shortcut: tune when chapter pacing needs finer bites


def slug(text: str) -> str:
    s = text.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-") or "section"


def main() -> int:
    data = json.loads(VERSES_PATH.read_text(encoding="utf-8"))
    verses = data["verses"]
    by_ch: dict[int, list] = defaultdict(list)
    for v in verses:
        by_ch[int(v["chapter"])].append(v)
    for ch in by_ch:
        by_ch[ch].sort(key=lambda x: int(x["verse"]))

    chunks = []
    for ch in sorted(by_ch):
        rows = by_ch[ch]
        title = rows[0].get("chapterTitle") or f"Chapter {ch}"
        aspect = slug(title)
        for i in range(0, len(rows), CHUNK_SIZE):
            part = rows[i : i + CHUNK_SIZE]
            start = int(part[0]["verse"])
            end = int(part[-1]["verse"])
            chunk_id = f"ch{ch:02d}_{aspect}_v{start}-{end}"
            chunks.append(
                {
                    "chunk_id": chunk_id,
                    "chapter": ch,
                    "verse_start": start,
                    "verse_end": end,
                    "life_aspect": aspect,
                    "life_aspect_label": title,
                    "overview": f"Chapter {ch} ({title}), verses {start}–{end}.",
                    "takeaway": "Read the translation in this section; meaning comes from the source text below.",
                    "vo_file": f"audio/vo/{chunk_id}.mp3",
                    "image_file": f"assets/themes/{aspect}.svg",
                }
            )

    # Continuity: every verse exactly once
    covered: set[tuple[int, int]] = set()
    for c in chunks:
        for n in range(c["verse_start"], c["verse_end"] + 1):
            key = (c["chapter"], n)
            assert key not in covered, f"overlap {key}"
            covered.add(key)
    expected = {(int(v["chapter"]), int(v["verse"])) for v in verses}
    missing = expected - covered
    extra = covered - expected
    assert not missing, f"missing {sorted(missing)[:5]}..."
    assert not extra, f"extra {sorted(extra)[:5]}..."

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": 1,
        "source": "verses.json",
        "translation": data.get("translation", ""),
        "chunk_size": CHUNK_SIZE,
        "chunks": chunks,
    }
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(chunks)} chunks → {OUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

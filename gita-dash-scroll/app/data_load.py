"""Load verses + chunk manifest once."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=1)
def load() -> tuple[dict, list[dict], dict[tuple[int, int], dict]]:
    verses_doc = json.loads((ROOT / "data" / "verses.json").read_text(encoding="utf-8"))
    chunks_doc = json.loads(
        (ROOT / "data" / "segments" / "chunks.json").read_text(encoding="utf-8")
    )
    index = {
        (int(v["chapter"]), int(v["verse"])): v for v in verses_doc["verses"]
    }
    return verses_doc, chunks_doc["chunks"], index


def verses_for_chunk(chunk: dict, index: dict[tuple[int, int], dict]) -> list[dict]:
    ch = int(chunk["chapter"])
    return [
        index[(ch, n)]
        for n in range(int(chunk["verse_start"]), int(chunk["verse_end"]) + 1)
        if (ch, n) in index
    ]

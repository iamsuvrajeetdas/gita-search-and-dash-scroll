from __future__ import annotations

from dash import html

from app.components.chunk_section import chunk_section
from app.components.nav import chapter_nav
from app.data_load import load, verses_for_chunk


def build_layout() -> html.Div:
    verses_doc, chunks, index = load()
    sections = [chunk_section(c, verses_for_chunk(c, index)) for c in chunks]
    return html.Div(
        [
            html.Aside(
                [
                    html.H1("Bhagavad Gita", className="brand"),
                    html.P(
                        verses_doc.get("translation") or "",
                        className="brand-sub",
                    ),
                    chapter_nav(chunks),
                ],
                className="sidebar",
            ),
            html.Main(sections, className="scroll-main", role="main"),
        ],
        className="shell",
    )

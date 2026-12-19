from __future__ import annotations

from dash import html


def chapter_nav(chunks: list[dict]) -> html.Nav:
    chapters = sorted({int(c["chapter"]) for c in chunks})
    first_by_ch: dict[int, str] = {}
    for c in chunks:
        ch = int(c["chapter"])
        if ch not in first_by_ch:
            first_by_ch[ch] = c["chunk_id"]

    links = [
        html.A(
            f"Ch {ch}",
            href=f"#{first_by_ch[ch]}",
            className="nav-link",
        )
        for ch in chapters
    ]
    return html.Nav(
        [html.P("Chapters", className="nav-label"), html.Div(links, className="nav-links")],
        className="chapter-nav",
        **{"aria-label": "Chapter navigation"},
    )

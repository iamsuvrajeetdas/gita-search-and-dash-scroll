from __future__ import annotations

from pathlib import Path

from dash import html

ROOT = Path(__file__).resolve().parents[2]


def chunk_section(chunk: dict, verses: list[dict]) -> html.Section:
    aspect = chunk["life_aspect"]
    img_src = f"/assets/themes/{aspect}.svg"
    vo_path = ROOT / chunk["vo_file"]
    audio = (
        html.Audio(src=f"/{chunk['vo_file']}", controls=True, className="chunk-audio")
        if vo_path.is_file()
        else html.P("Voiceover not generated yet.", className="chunk-audio-missing")
    )

    verse_nodes = []
    for v in verses:
        verse_nodes.append(
            html.Article(
                [
                    html.H4(f"BG {v['ref']}", className="verse-ref"),
                    html.P(v.get("sanskrit") or "", className="verse-sa"),
                    html.P(v.get("transliteration") or "", className="verse-iast"),
                    html.P(v.get("text") or "", className="verse-en"),
                ],
                className="verse",
            )
        )

    return html.Section(
        [
            html.Img(
                src=img_src,
                alt=chunk["life_aspect_label"],
                className="chunk-image",
            ),
            html.Header(
                [
                    html.P(
                        f"Chapter {chunk['chapter']} · {chunk['life_aspect_label']}",
                        className="chunk-kicker",
                    ),
                    html.H2(
                        f"Verses {chunk['verse_start']}–{chunk['verse_end']}",
                        className="chunk-title",
                    ),
                    html.P(chunk["overview"], className="chunk-overview"),
                    html.P(chunk["takeaway"], className="chunk-takeaway"),
                ]
            ),
            audio,
            html.Div(verse_nodes, className="verse-list"),
        ],
        id=chunk["chunk_id"],
        className="chunk-section",
    )

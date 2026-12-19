"""Run: from gita-dash-scroll/ → python -m app.main"""

from __future__ import annotations

from pathlib import Path

from dash import Dash

from app.layouts.root import build_layout

ROOT = Path(__file__).resolve().parents[1]

app = Dash(
    __name__,
    assets_folder=str(ROOT / "assets"),
    title="Bhagavad Gita · Scroll",
)
app.layout = build_layout
server = app.server


def main() -> None:
    # Serve audio/ from project root for vo_file paths
    from flask import send_from_directory

    @server.route("/audio/<path:path>")
    def audio(path: str):
        return send_from_directory(ROOT / "audio", path)

    app.run(debug=False, host="127.0.0.1", port=8050)


if __name__ == "__main__":
    main()

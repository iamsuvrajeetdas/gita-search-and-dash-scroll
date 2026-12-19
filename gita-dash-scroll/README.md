# Bhagavad Gita · Dash scroll

Token-efficient scroll reader: static verse JSON + chunk manifest + reusable theme SVGs. No LLM at runtime.

## Run

```bash
cd gita-dash-scroll
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build_segments.py
.venv/bin/python scripts/make_theme_svgs.py
.venv/bin/python -m app.main
```

Open http://127.0.0.1:8050/

## Notes

- Translation source: Swami Sivananda (`data/verses.json`).
- Chunks: ~15 verses each; life-aspect labels come from chapter titles in the data.
- Voiceover files are optional placeholders under `audio/vo/` (see `scripts/generate_assets.md`).

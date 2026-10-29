# Ask Krishna — Notes-inspired Gita Search

Standalone scripture search for **Ask Krishna AI / Bhagavad Gita** (`com.hnix.bhagavad_gita_ai`), patterned after Apple Notes search (live field, Top Hits + results, match highlighting, jump-to verse).

Scroll The Bible (`com.gabrieljacobson.biblescroll`) source was **not found** on this machine; this workspace project is the implementable scripture surface tied to the HNIX/Gita product context.

## Try it

```bash
cd "/Users/suvrajeet/Documents/New project/ask-krishna-gita-search"
python3 -m http.server 8765
```

Open http://127.0.0.1:8765 — type words (`duty`, `yoga`) or references (`2.47`), then tap a result.

## Layout

- `index.html` — Notes-like search chrome + reader
- `css/styles.css` — UI
- `js/search.js` — incremental search, ranking, highlights
- `js/app.js` — wire-up
- `data/verses.json` — 701 Bhagavad Gita verses
- `NOTES_SEARCH_EVIDENCE.md` — Notes reverse-engineering evidence

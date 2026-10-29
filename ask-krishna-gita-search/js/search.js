/**
 * Notes-inspired incremental scripture search.
 *
 * Ported behaviors grounded in Apple Notes evidence:
 * - Live query on each keystroke with short debounce
 * - Prefix-biased ranking (prefixMatchingQueryStringForSearchString:)
 * - Sectioned results: Top Hits + Verses (ICSectionedSearchResults / Top Hits)
 * - Match highlighting (highlightSearchMatchesForStrings: / RegexMatchFinder)
 * - Jump-to selection (pushNoteSelection / selectSearchIndexableInWindow)
 */

const DEBOUNCE_MS = 120;
const TOP_HITS = 3;
const MAX_RESULTS = 80;

function normalize(s) {
  return (s || "")
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .toLowerCase();
}

function tokenize(q) {
  return normalize(q)
    .split(/[^a-z0-9.]+/i)
    .filter(Boolean);
}

/** Score a verse against query tokens. Higher = better. */
export function scoreVerse(verse, tokens, rawQuery) {
  if (!tokens.length) return 0;
  const ref = normalize(verse.ref);
  const chapterTitle = normalize(verse.chapterTitle);
  const text = normalize(verse.text);
  const translit = normalize(verse.transliteration);
  const haystacks = [
    { s: ref, w: 12 },
    { s: chapterTitle, w: 6 },
    { s: text, w: 3 },
    { s: translit, w: 2 },
  ];

  let score = 0;
  let matchedAll = true;

  for (const token of tokens) {
    let best = 0;
    for (const { s, w } of haystacks) {
      if (!s) continue;
      if (s === token) best = Math.max(best, 100 * w);
      else if (s.startsWith(token) || s.split(/\s+/).some((p) => p.startsWith(token)))
        best = Math.max(best, 40 * w);
      else if (s.includes(token)) best = Math.max(best, 15 * w);
    }
    if (best === 0) {
      matchedAll = false;
      break;
    }
    score += best;
  }
  if (!matchedAll) return 0;

  // Exact reference typed like "2.47" or "BG 2.47"
  const refMatch = normalize(rawQuery).match(/(\d+)\s*[.:]\s*(\d+)/);
  if (refMatch) {
    const want = `${refMatch[1]}.${refMatch[2]}`;
    if (ref === want) score += 500;
  }

  // Prefer shorter verses slightly once matched (Notes-like relevance tilt)
  score += Math.max(0, 40 - Math.min(40, verse.text.length / 20));
  return score;
}

export function searchVerses(verses, query, { limit = MAX_RESULTS } = {}) {
  const q = (query || "").trim();
  if (!q) return { topHits: [], verses: [], query: "" };
  const tokens = tokenize(q);
  if (!tokens.length) return { topHits: [], verses: [], query: q };

  const ranked = [];
  for (const v of verses) {
    const score = scoreVerse(v, tokens, q);
    if (score > 0) ranked.push({ verse: v, score });
  }
  ranked.sort((a, b) => b.score - a.score || a.verse.id - b.verse.id);
  const sliced = ranked.slice(0, limit);
  const topHits = sliced.slice(0, TOP_HITS);
  return { topHits, verses: sliced, query: q, tokens };
}

/** Build highlighted HTML snippet around first match. */
export function highlightSnippet(text, tokens, maxLen = 140) {
  const raw = text || "";
  if (!tokens?.length) return escapeHtml(raw.slice(0, maxLen));
  const lower = normalize(raw);
  let firstIdx = -1;
  let firstLen = 0;
  for (const t of tokens) {
    const i = lower.indexOf(t);
    if (i >= 0 && (firstIdx < 0 || i < firstIdx)) {
      firstIdx = i;
      firstLen = t.length;
    }
  }
  let start = 0;
  let end = Math.min(raw.length, maxLen);
  if (firstIdx >= 0) {
    start = Math.max(0, firstIdx - 36);
    end = Math.min(raw.length, start + maxLen);
  }
  let slice = raw.slice(start, end);
  if (start > 0) slice = "…" + slice;
  if (end < raw.length) slice = slice + "…";

  const pattern = tokens
    .slice()
    .sort((a, b) => b.length - a.length)
    .map(escapeRegExp)
    .join("|");
  const re = new RegExp(`(${pattern})`, "gi");
  return escapeHtml(slice).replace(re, "<mark>$1</mark>");
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function escapeRegExp(s) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export function createDebouncedSearcher(verses, onResults) {
  let timer = null;
  let generation = 0;
  return {
    query(q) {
      clearTimeout(timer);
      const gen = ++generation;
      timer = setTimeout(() => {
        const results = searchVerses(verses, q);
        if (gen === generation) onResults(results);
      }, DEBOUNCE_MS);
    },
    flush(q) {
      clearTimeout(timer);
      const results = searchVerses(verses, q);
      onResults(results);
      return results;
    },
  };
}

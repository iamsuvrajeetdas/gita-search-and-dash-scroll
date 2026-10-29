import {
  createDebouncedSearcher,
  highlightSnippet,
} from "./search.js";

const qInput = document.getElementById("q");
const clearBtn = document.getElementById("clear");
const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("results");
const readerEl = document.getElementById("reader");
const resultsPane = document.querySelector(".results-pane");
const backBtn = document.getElementById("back");

let verses = [];
let lastTokens = [];
let searcher = null;

function showResultsView() {
  readerEl.hidden = true;
  resultsPane.hidden = false;
}

function openVerse(verse) {
  resultsPane.hidden = true;
  readerEl.hidden = false;
  document.getElementById("reader-ref").textContent = `BG ${verse.ref}`;
  document.getElementById("reader-title").textContent =
    verse.chapterTitle || `Chapter ${verse.chapter}`;
  document.getElementById("reader-sanskrit").textContent = verse.sanskrit || "";
  document.getElementById("reader-translit").textContent =
    verse.transliteration || "";
  document.getElementById("reader-text").innerHTML = highlightSnippet(
    verse.text,
    lastTokens,
    2000
  );
  readerEl.scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderSection(title, items) {
  if (!items.length) return "";
  const rows = items
    .map(({ verse }) => {
      const snippet = highlightSnippet(verse.text, lastTokens);
      return `<button type="button" class="result" data-id="${verse.id}">
        <p class="result-ref">BG ${verse.ref}</p>
        <p class="result-title">${escapeText(verse.chapterTitle || "")}</p>
        <p class="result-snippet">${snippet}</p>
      </button>`;
    })
    .join("");
  return `<section class="section">
    <h2 class="section-title">${title}</h2>
    ${rows}
  </section>`;
}

function escapeText(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function renderResults(payload) {
  lastTokens = payload.tokens || [];
  clearBtn.hidden = !payload.query;

  if (!payload.query) {
    statusEl.textContent = `Search ${verses.length} verses (Swami Sivananda)`;
    resultsEl.innerHTML = "";
    return;
  }

  const count = payload.verses.length;
  statusEl.textContent =
    count === 0
      ? `No Results for “${payload.query}”`
      : `${count} result${count === 1 ? "" : "s"}`;

  if (count === 0) {
    resultsEl.innerHTML = `<p class="empty">Try another word, or a reference like 2.47</p>`;
    return;
  }

  const rest = payload.verses.slice(payload.topHits.length);
  resultsEl.innerHTML =
    renderSection("Top Hits", payload.topHits) +
    renderSection("Verses", rest);

  resultsEl.querySelectorAll(".result").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = Number(btn.dataset.id);
      const verse = verses.find((v) => v.id === id);
      if (verse) openVerse(verse);
    });
  });
}

async function boot() {
  statusEl.textContent = "Loading Gita…";
  const res = await fetch("./data/verses.json");
  if (!res.ok) throw new Error(`Failed to load verses (${res.status})`);
  const data = await res.json();
  verses = data.verses || [];
  searcher = createDebouncedSearcher(verses, renderResults);
  statusEl.textContent = `Search ${verses.length} verses (Swami Sivananda)`;
  qInput.focus();
}

qInput.addEventListener("input", () => {
  showResultsView();
  searcher?.query(qInput.value);
});

clearBtn.addEventListener("click", () => {
  qInput.value = "";
  clearBtn.hidden = true;
  showResultsView();
  searcher?.flush("");
  qInput.focus();
});

backBtn.addEventListener("click", () => {
  showResultsView();
  qInput.focus();
});

boot().catch((err) => {
  statusEl.textContent = String(err.message || err);
});

# Apple Notes search — evidence (macOS)

Target: `/System/Applications/Notes.app` (executable `Contents/MacOS/Notes`).
Supporting frameworks live primarily in the dyld shared cache:
`NotesShared.framework`, `NotesUI.framework` (on-disk stubs only).
Spotlight plugin (on disk):
`Notes.app/Contents/PlugIns/com.apple.Notes.SpotlightIndexExtension.appex`.

Hopper/REA deep decompile timed out repeatedly on this host; evidence below is from
`strings`, `nm`, and `dyld_info` against the live system binaries (Oct 2026).

## Entry points (UI → handlers)

From `Notes` Mach-O strings / ObjC selectors:

- `ICMSearchField`, `ICMSearchFieldCell`, `ICMSearchFieldDelegate`
- `ICMTokenizedSearchField` + `tokenizedSearchField:didUpdateTokens:`
- Logging: `ICMSearchField textDidChange start/end`
- Results refresh: `ICMSearchNoteListArrayController updateSearchResults start/end`
- Selection: `-[ICMMainWindowController selectSearchIndexableInWindow:…]`
- Selection push APIs: `pushNoteSelectionWithObjectID:…searchResult:`

## Indexing / query stack

**Core Spotlight path (confirmed):**

- Spotlight extension class `ICIndexRequestHandler`
- Methods: `searchableIndex:reindexAllSearchableItemsWithAcknowledgementHandler:`,
  `reindexSearchableItemsWithIdentifiers:acknowledgementHandler:`,
  `initializeSearchIndexerDataSourceWithPersistentContainer:`
- Strings: `SearchIndexer`, `Spotlight item processing`, `Spotlight reindex staging`
- NotesShared exports: `ICSearchIndexer` / modern indexer data sources;
  `associateAppEntity(with: CSSearchableItemAttributeSet)` on notes/folders/attachments
- NotesUI: `ICSearchQueryOperation.searchResults(queryString:rankingQueries:)` → `[CSSearchableItem]`

**Also present (filtering / local query model):**

- `NSPredicate` typed properties and `ICQueryType.predicate`
- `ICSearchQuery`, `ICSearchQueryOperation`, `ICSearchQueryParser`,
  `ICSearchQuerySegment`, `ICSearchQueryTokenizer`
- `ICSearchResultsQuery`, `ICSectionedSearchResults`

**Unknown / not confirmed:** dedicated SQLite FTS tables inside Notes store
(datastore XPC exists; FTS not proven from exported symbols).

## Matching semantics

Confirmed symbols/strings:

- `prefixMatchingQueryStringForSearchString:` — prefix-oriented query shaping
- `ICSearchQueryTokenizer` — tokenization
- `ICSearchResultRegexMatchFinder`, `highlightSearchMatchesForStrings:`,
  `highlightSearchMatchesForRegexFinder:`
- `firstMatchingRange` / `firstMatchingRangeInNote` / `refreshFirstMatchingRange`
- `caseInsensitiveCompare:` appears in Notes binary (case folding used somewhere)
- Tokens / scoped search: `ICSearchToken`, `ICMSearchFieldScopedTokenAttachment`,
  `_CSSuggestionToken`

**Unknown:** exact diacritic folding policy; whether body uses pure substring vs
token-prefix only; folder-scope defaults beyond UI token menus.

Pinned / Recently Deleted appear as first-class list concepts (`Pinned`,
`Recently Deleted Note`, visibility testing helpers) — search results can be
filtered via `filterSearchResultsUsingVisiblityTesting:` / visibility testing
blocks. Exact inclusion rules for deleted notes in default search: **unknown**.

## Ranking / presentation

- `ICRankingQueriesDefinition`, `ICRankingQueryDescriptor`,
  `ICSearchRankingStrategySwitch`, `kICSearchRankingCurrentStrategyKey`
- Section identifiers: `ICNoteSearchDataSourceTopHitsSectionIdentifier`,
  `…NoteSectionIdentifier`, `…AttachmentSectionIdentifier`,
  `…SuggestionsSectionIdentifier`
- Headers: `ICMNoteListSearchResultSectionHeader` with `_topHitHeader`,
  note/attachment headers
- Result types: `ICSearchResult`, `NoteSearchResult`, `AttachmentSearchResult`,
  `TableSearchResult`
- Suggestions: `ICSearchSuggestionsContext`, `ICSearchSuggestionsQuery`,
  `ICSearchMaximumSuggestionCount`

## Incremental / as-you-type

- `textDidChange:` / `controlTextDidChange:` on search field
- Explicit start/end logs around `ICMSearchField textDidChange`
- `updateSearchResults` / `updateSearchResults:clearPreviousResults:`
- `ICSearchQueryOperation queryOperationQueue suspended: %d`
- Notification: `ICSearchResultsDidUpdateNotification` (NotesUI)

## Computer Use / UI observation

Blocked on this machine: Screen Recording permission for Computer Use was not
granted. UI behavior above is inferred from selectors/strings, not live AX traces.

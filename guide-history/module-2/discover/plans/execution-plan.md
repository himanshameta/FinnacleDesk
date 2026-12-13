# Execution Plan - Module 2: RAG over the Handbook

## Files to Modify

### 1. `build_index.py`
**Function to implement:** `split_into_rules(text)` (line ~60)

**What changes:**
- Replace `raise NotImplementedError(...)` with the parsing logic
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the text
- Extract rule_id (group 1) and title (group 2) from each match
- Capture text from match end to next match start (or end of text)
- Strip whitespace from text, build full_content
- Return list of dicts with rule_id, title, text, full_content

**Why here:** This is the only parsing function—it runs once during index building to prepare the 12 passages for embedding.

---

### 2. `handbook_search.py`
**Functions to implement:** `search(question)` and `found_rule_ids(reply, passages)` (lines ~52 and ~65)

#### Function 1: `search(question)`

**What changes:**
- Replace `raise NotImplementedError(...)` with the search logic
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the ChromaDB collection (lets FileNotFoundError propagate)
- Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract results from Chroma's response format
- For each result, build a dict with rule_id, title, text, source from metadata
- Calculate score as `max(0, min(1, 1 - distance))` and add to dict
- Return list of passage dicts, best first

**Why here:** This is the retrieval function—it runs on every user question to find relevant handbook passages.

**Error handling:** Let FileNotFoundError from `open_collection()` propagate unchanged—the given helper already has the clear message "The handbook index is missing. Please run: uv run build_index.py". Do not catch or swallow this error.

#### Function 2: `found_rule_ids(reply, passages)`

**What changes:**
- Replace `raise NotImplementedError(...)` with the filtering logic
- Extract all rule IDs from reply using `RULE_ID.findall(reply)` (case-sensitive pattern already defined)
- Build a set of rule IDs that exist in passages: `{p["rule_id"] for p in passages}`
- Iterate through reply's IDs in order, keeping only those in the passages set
- Use a set or list to track already-seen IDs to avoid duplicates
- Return list of unique IDs in order of first mention

**Why here:** This is the citation filter—it runs after Gemini replies to remove hallucinated rule IDs.

---

## Tests to Run

### Unit tests (automated)
**Command:** `uv run pytest tests/test_module2.py`

**What it checks:**
- `split_into_rules()` produces 12 rules with correct structure
- FIN-001 text contains "2,500" but not "FIN-003" (boundary check)
- `search()` with fake embedder ranks FIN-003 first with score > 0.99
- Scores are in [0, 1] range and descending order
- `found_rule_ids()` filters out FIN-099 (not in passages), keeps FIN-001
- Handler integration: reply mentioning FIN-099 shows no citation for it

**Expected result:** All tests pass except the live test (which is skipped without RUN_LIVE=1)

### Build index (integration)
**Command:** `uv run build_index.py`

**What it checks:**
- Full pipeline: download/load handbook, clean, split, embed, store
- Ends with "Rules indexed: 12"

**Expected result:** Index created in `chroma_data/`, 12 rules embedded

### CLI smoke test (end-to-end)
**Command 1:** `uv run ask.py "What is my meal limit?" --as E012`

**What it checks:**
- Question retrieves FIN-001 (meal rule)
- Reply cites FIN-001 in citations list
- No fake rule IDs appear as sources

**Command 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**What it checks:**
- Reply about non-existent rule shows no citation for FIN-099
- Confidence level is "unsure" or no citations shown

### Validation suite
**Command:** `uv run check.py`

**What it checks:**
- All Module 1 checks still pass (chat endpoint, Gemini, etc.)
- Handbook index exists (new check for Module 2)

**Expected result:** 8/8 checks pass

---

## What We Will NOT Do

**No changes to:**
- The download, cleaning, embedding or storage logic in `build_index.py`
- The `open_collection()` and `embed_question()` helpers in `handbook_search.py`
- `handler.py`, `main.py`, or the UI in `ui/`
- The locked test file `tests/test_module2.py`
- Library versions (chromadb stays at 1.5.9)

**No new features:**
- No query rewriting or expansion
- No re-ranking or score boosting
- No caching of search results
- No fallback to full-text search
- No configuration of TOP_K (stays at 5)

**Scope boundary:**
This module implements the three core RAG functions as specified in the student guide. Any improvements to search quality, performance, or observability are out of scope and can be suggested at Finish.

---

## Work Units

This is **one unit of work** with three tightly coupled functions:
1. Parse handbook → 2. Search passages → 3. Filter citations

All three must work together for the RAG pipeline to function, so they'll be implemented and tested as a single unit.

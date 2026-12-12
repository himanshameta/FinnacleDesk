# Requirements - Module 2: RAG over the Handbook

## Goal
Enable FinnacleDesk to answer Finance policy questions using the company handbook as the source of truth, not Gemini's general knowledge. The desk must show only verified sources so the finance team can trust every citation.

## Functional Requirements

### FR1: Split handbook into searchable rules
**What:** Parse the Finance handbook text into individual rules, each as a separate passage for the vector database.

**How it works:** The function `split_into_rules(text)` finds every heading that matches `RULE_ID_PATTERN` (e.g., "### **FIN-001 Meals**"), extracts the rule ID (FIN-001) and title (Meals), and captures the text from the end of that heading to the start of the next heading (or end of file). Leading and trailing whitespace is stripped from the text.

**Output:** A list of dicts in handbook order, each with:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's content, trimmed
- `full_content`: The string `f"{rule_id} {title}\n\n{text}"` that gets embedded

**Test:** Split the saved handbook into 12 rules, with FIN-001's text containing "2,500" but not "FIN-003".

---

### FR2: Search handbook by semantic similarity
**What:** Given a question, return the most relevant handbook passages using vector similarity search.

**How it works:** The function `search(question)` converts the question to an embedding vector using `embed_question()`, queries the ChromaDB collection (opened with `open_collection()`), and returns the top 5 (TOP_K) closest passages.

**Error handling:** If `open_collection()` raises FileNotFoundError (index not built), `search()` lets it propagate with the clear message "The handbook index is missing. Please run: uv run build_index.py". The function does not catch or swallow this error—the caller (handler.py) already has a try-except that continues gracefully without handbook context.

**Scoring:** Each passage gets a score from 0 to 1, calculated as `1 - cosine_distance`. The score is clamped to [0, 1] using `max(0, min(1, score))` to handle any edge cases.

**Output:** A list of up to 5 passages, best match first, each dict with:
- `rule_id`, `title`, `text`, `source`: From the passage's metadata
- `score`: Similarity score from 0 to 1

**Test:** With a fake embedder pointing at FIN-003, that rule scores > 0.99 and comes first. All scores are in [0, 1] and descending.

---

### FR3: Show only real sources
**What:** Filter the reply to show only rule IDs that the search actually found, preventing Gemini from inventing fake citations.

**How it works:** The function `found_rule_ids(reply, passages)` scans the reply text for all strings matching the RULE_ID pattern (capital letters, hyphen, three digits). It keeps only IDs that appear in the passages list, returning them in the order the reply first mentions each one (no duplicates).

**Matching:** Case-sensitive. FIN-001 matches, but fin-001 or FIN-99 do not.

**Output:** A list of rule IDs (strings), in order of first mention in the reply.

**Test:** Given passages with FIN-001 and FIN-003, and a reply mentioning "FIN-099 and FIN-001 (FIN-001)", return only ["FIN-001"]. FIN-099 is excluded because it wasn't in the search results.

---

## Guardrails

### G1: No hallucinated sources
**What must never happen:** A made-up rule ID (like FIN-099) appearing as a citation when the search never found it.

**How code enforces it:** `found_rule_ids()` acts as a filter, checking every rule ID in the reply against the passages list. Only IDs from the actual search results pass through. The handler uses this filtered list to build the citations, so users never see fake sources.

### G2: No data corruption
**What must never happen:** The handbook splitting breaking on valid input, or search returning malformed passages.

**How code enforces it:** 
- `split_into_rules()` uses the given `RULE_ID_PATTERN` and processes the entire text, including empty rules (they just have empty text).
- `search()` uses the given `open_collection()` and `embed_question()` helpers unchanged, and clamps scores to [0, 1].
- Both functions return well-formed dicts with all required fields.

### G3: No leaked API keys
**What must never happen:** API keys printed to logs, returned in responses, or committed to git.

**How code enforces it:** All three functions are pure data processing—no API key access. Keys stay in `.env` and are only used by the given helpers (`embed_question()`, `embed_passages()`).

---

## Testing Strategy

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Split into 12 rules | Unit test with saved handbook | 12 rules extracted, FIN-001 has "2,500" not "FIN-003" |
| FR2: Search returns top matches | Unit test with fake embedder | FIN-003 scores > 0.99 and ranks first |
| FR2: Scores in valid range | Unit test with fake embedder | All scores between 0 and 1, descending order |
| FR3: Filter fake rule IDs | Unit test with mock passages/reply | FIN-099 excluded, FIN-001 kept |
| FR3: Order of first mention | Unit test with mock passages/reply | IDs in reply's order, no duplicates |
| G1: No hallucinated sources | Integration test via handler | Reply citing FIN-099 shows zero citations for it |
| All: Real index works | Live test (manual, with key) | "meal limit" finds FIN-001 in top 3 |
| All: Build index completes | Integration test | `build_index.py` ends with "Rules indexed: 12" |
| All: Chat works end-to-end | Integration test via CLI | `ask.py "What is my meal limit?"` returns reply with FIN-001 citation |

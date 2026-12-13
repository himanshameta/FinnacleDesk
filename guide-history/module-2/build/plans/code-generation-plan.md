# Code Generation Plan - Module 2: RAG over the Handbook

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Store each match's start position, rule_id (group 1), and title (group 2)
- [x] Loop through matches, capturing text from match.end() to next match start
- [x] For the last rule, capture from match.end() to end of text
- [x] Strip leading/trailing whitespace from each rule's text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content

**How to test:** Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text`

---

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get query vector
- [x] Call `open_collection()` to get ChromaDB collection (let FileNotFoundError propagate)
- [x] Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract from Chroma's response: `ids[0]`, `distances[0]`, `metadatas[0]`
- [x] Loop through results, building a dict for each passage:
  - [x] Extract rule_id, title, text, source from metadata
  - [x] Calculate score: `max(0, min(1, 1 - distance))`
  - [x] Add score to passage dict
- [x] Return list of passage dicts (already in best-first order from Chroma)

**Chroma query response format:**
```python
{
    'ids': [['FIN-003', 'FIN-009', ...]],           # nested list
    'distances': [[0.001, 0.15, ...]],              # nested list
    'metadatas': [[{rule_id, title, text, source}, ...]]  # nested list
}
```

**How to test:** Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields`

---

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract passage rule IDs into a set: `passage_ids = {p["rule_id"] for p in passages}`
- [x] Find all rule IDs in reply: `mentioned_ids = RULE_ID.findall(reply)`
- [x] Create empty list `result` and set `seen` for tracking
- [x] Loop through mentioned_ids in order:
  - [x] If ID is in passage_ids AND not in seen:
    - [x] Add to result list
    - [x] Add to seen set
- [x] Return result list

**How to test:** Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source`

---

### Step 4: Run all tests
- [x] Run `uv run pytest tests/test_module2.py` - all tests pass (live test skipped)
- [x] Run `uv run build_index.py` - ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - no citation for FIN-099
- [x] Run `uv run check.py` - all 8 checks pass

---

## Key Implementation Details

**Pattern matching:**
- `RULE_ID_PATTERN` already defined: `re.compile(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*', re.MULTILINE)`
- `RULE_ID` already defined: `re.compile(r"\b[A-Z]+-\d{3}\b")`

**Score clamping:**
```python
score = max(0, min(1, 1 - distance))
```

**Preserving order:**
- `split_into_rules()`: handbook order (order of matches in text)
- `search()`: best-first (Chroma's default order)
- `found_rule_ids()`: order of first mention in reply

**Edge cases:**
- Empty rule text (no content between headings): include with empty string
- No matches in reply: return empty list
- All mentions are fake IDs: return empty list
- Duplicate mentions in reply: return each ID only once

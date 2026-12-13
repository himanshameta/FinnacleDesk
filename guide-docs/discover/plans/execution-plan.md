# Module 4 Execution Plan

## Files to Change

### `claim_rules.py`
Replace the `NotImplementedError` in `decide_claim()` with the implementation of the three rules. This is the only application file that changes.

**What will be added:**
1. Helper function to normalize vendor names (lowercase, collapse whitespace)
2. Build a set of (normalized_vendor, date) pairs from `earlier_claims` for fast duplicate lookup
3. Parse the expense_date string to a `datetime.date` object
4. Check FIN-001: compare claim amount to the meal limit for the grade
5. Check FIN-003: calculate age in days and compare to max_age_days
6. Check FIN-008: look up (normalized_vendor, date) in the duplicate set
7. Build the three check dictionaries with rule_id, name, checked, and passed
8. Determine the decision and decided_by based on which checks passed
9. Return the result dictionary

## Tests to Run

### `uv run pytest tests/test_module4.py`
All 12 tests in the locked test file must pass. These cover:
- Amounts at, under, and over the meal limit
- Different grade limits
- Unknown grades
- Dates at and past the 30-day deadline
- Duplicate detection with case and whitespace variations
- Same vendor on different days (not a duplicate)
- Decision precedence when multiple rules fail
- Check structure with what was compared

### `uv run pytest`
All tests from earlier modules must still pass, confirming we haven't broken existing functionality.

### `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
Integration test: file a real receipt and confirm it is approved automatically with AUTO-001. This tests the full flow from receipt reading through claim decision.

### `uv run check.py`
Code quality check: all lines must pass, confirming the implementation follows project standards.

## What We Will Not Do

- Change any of the given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`)
- Modify the locked test file `tests/test_module4.py`
- Add extra features beyond the three rules described in the docstring
- Make any AI calls, file reads, database access, or clock reads inside `decide_claim()`
- Add configuration files or dependencies

This is a focused change: one function in one file, implementing the three rules exactly as specified in the docstring and tested by the locked tests.

# Module 4 Code Generation Plan

## Implementation Steps for `decide_claim()` in `claim_rules.py`

- [x] **Step 1:** Write a helper function `_normalize_vendor(vendor: str) -> str` that converts the vendor name to lowercase and collapses all whitespace to single spaces (strip leading/trailing, replace any sequence of whitespace with one space). This ensures "Cafe  Aroma " becomes "cafe aroma" and matches "CAFE AROMA".

- [x] **Step 2:** Build the duplicate detection set at the start of `decide_claim()`. Iterate through `earlier_claims`, normalize each vendor, parse each expense_date string to a date, and add the tuple `(normalized_vendor, date)` to a set. This set enables O(1) duplicate lookup.

- [x] **Step 3:** Parse the claim's `expense_date` string (format YYYY-MM-DD) to a `datetime.date` object using `date.fromisoformat()`. This allows date arithmetic for the deadline check.

- [x] **Step 4:** Normalize the claim's vendor name using the helper function from Step 1.

- [x] **Step 5:** Implement FIN-001 meal limit check. Look up the grade in `rules["meal_limit"]`. If the grade exists and the amount is at or under the limit, the check passes. If the grade doesn't exist or the amount is over the limit, the check fails. Build the check dictionary with rule_id "FIN-001", name "Meal limit for grade", a "checked" string showing the amount compared to the limit (or noting the grade has no limit), and the passed boolean.

- [x] **Step 6:** Implement FIN-003 deadline check. Calculate age as `(today - expense_date).days` and compare to `rules["max_age_days"]`. If age is at most max_age_days, the check passes; otherwise it fails. Build the check dictionary with rule_id "FIN-003", name "Expense within deadline", a "checked" string showing the age in days compared to the limit, and the passed boolean.

- [x] **Step 7:** Implement FIN-008 duplicate check. Look up the tuple `(normalized_vendor, expense_date)` in the duplicate set from Step 2. If found, the check fails (duplicate); otherwise it passes. Build the check dictionary with rule_id "FIN-008", name "Not a duplicate", a "checked" string showing the vendor and date, and the passed boolean.

- [x] **Step 8:** Determine the decision and decided_by based on which checks passed. Use the logic from FR4: if FIN-008 failed, refuse with FIN-008; else if FIN-003 failed, refuse with FIN-003; else if FIN-001 failed, manager_review with empty decided_by; else all passed, approve with AUTO-001.

- [x] **Step 9:** Return the result dictionary with keys "decision", "decided_by", and "checks" (a list containing the three check dictionaries in order: FIN-001, FIN-003, FIN-008).

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` to verify all 12 locked tests pass.

- [x] **Step 11:** Run `uv run pytest` to verify all earlier module tests still pass.

- [x] **Step 12:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify the response is "Approved automatically (AUTO-001)".

- [x] **Step 13:** Run `uv run check.py` and verify every line passes.

## Key Technical Choices

**Vendor normalization:** Use `" ".join(vendor.split())` which handles all whitespace types (spaces, tabs, newlines), strips leading/trailing whitespace, and collapses sequences to single spaces. Convert to lowercase with `.lower()`.

**Duplicate set:** A Python set of tuples `(str, date)` gives O(1) lookup. Build it once, use it for each check. The set automatically deduplicates if `earlier_claims` has the same vendor/date twice.

**Date parsing:** `date.fromisoformat(expense_date)` parses YYYY-MM-DD strings directly. The result is a `datetime.date` object that supports subtraction to calculate age.

**Check structure:** Each check dictionary must have exactly four keys: `rule_id` (str), `name` (str), `checked` (str describing what was compared), `passed` (bool). The tests verify this structure exists.

**Decision precedence:** Always evaluate all three rules and build all three checks. Then determine the decision: duplicates refuse immediately, then deadline, then limit sends to review, else approve. This ensures the checks list is complete even when an early rule fails.

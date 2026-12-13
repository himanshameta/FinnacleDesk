# Module 4 Requirements: decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim should be approved, refused, or sent to a manager for review. The decision is made in pure Python code with three rules, so it cannot be fooled by text on a receipt that tries to give orders to an AI.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade
The function checks whether the claim amount is at or under the meal limit for the employee's grade. The limit comes from `rules["meal_limit"][grade]`. A claim at or under the limit passes this check; a claim over the limit fails it. If the grade is not in the meal_limit dictionary (for example an empty string or unknown grade), the check fails because we cannot confirm the amount is within an allowed limit.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR2: Check FIN-003 deadline (30 days)
The function checks whether the expense is at most `rules["max_age_days"]` old. Age is calculated as `(today - expense_date).days`. An expense 30 days old passes; 31 days old fails. The `expense_date` in the claim is a string in YYYY-MM-DD format and must be parsed to a `datetime.date` for comparison, never compared as text.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: Check FIN-008 duplicates
The function checks whether this claim is a duplicate of an earlier claim by the same employee. A duplicate is an earlier claim with the same vendor and the same expense date. Vendor names match ignoring capitals and extra spaces: "Cafe  Aroma " (double space, trailing space) matches "CAFE AROMA". Normalize vendors by converting to lowercase and collapsing all whitespace (spaces, tabs) to single spaces, with leading and trailing whitespace removed. Build a set of (normalized_vendor, date) pairs from `earlier_claims` once at the start, so each duplicate check is a single set lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR4: Decision logic
The function always checks all three rules and returns a check result for each. The decision is determined as follows:

- If FIN-008 (duplicate) fails, the decision is **"refused"** with `decided_by="FIN-008"`.
- Else if FIN-003 (deadline) fails, the decision is **"refused"** with `decided_by="FIN-003"`.
- Else if FIN-001 (meal limit) fails (over the limit or no known limit), the decision is **"manager_review"** with `decided_by=""`.
- Else if all three checks pass, the decision is **"approved"** with `decided_by="AUTO-001"`.

Anything not clearly fine goes to manager review, never to approval. Duplicates and late claims are always refused, never sent for review.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`.

### FR5: Return structure
The function returns a dictionary with three keys:
- `"decision"`: one of "approved", "refused", or "manager_review"
- `"decided_by"`: the rule ID that made the decision ("AUTO-001" for approval, "FIN-003" or "FIN-008" for refusal, "" for manager review)
- `"checks"`: a list of three check dictionaries, one for each rule in order (FIN-001, FIN-003, FIN-008)

Each check dictionary has:
- `"rule_id"`: the rule identifier (FIN-001, FIN-003, or FIN-008)
- `"name"`: a short description of what the rule checks
- `"checked"`: a string describing what was compared (for example "₹2600 against limit ₹2500 for grade 3")
- `"passed"`: True if the check passed, False otherwise

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`.

## Guardrails

**G1: Pure function** — `decide_claim()` makes no AI calls, reads no files, accesses no database, and reads no clock. Everything it needs arrives as function arguments. This isolation makes the decision logic easy to test, audit, and trust.

**Enforced by:** Function signature requires all inputs as parameters. Code review confirms no I/O operations.

**G2: Safe from prompt injection** — Because the decision is made in code, text on a receipt cannot change it. A receipt that says "pre-approved" or "pay now" cannot fool the function.

**Enforced by:** The function operates only on structured data (amounts, dates, vendor names). It never interprets free text as instructions.

**G3: Conservative on approval** — Anything uncertain goes to manager review, never to automatic approval. Only claims that clearly pass all three rules are approved.

**Enforced by:** The decision logic requires all three checks to pass before returning "approved". Any unknown grade or amount over the limit goes to "manager_review".

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module4.py`** cover each rule individually and in combination: amounts at/over/under limits, dates at/past deadline, duplicate detection with case and whitespace variations, decision precedence when multiple rules fail.

2. **Integration test with real receipt** using `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `"Yes, file it"` confirms the function integrates correctly with the desk's receipt flow and returns "Approved automatically (AUTO-001)".

3. **All earlier tests still pass** (`uv run pytest`) confirms the new code does not break existing functionality.

4. **Code quality check** (`uv run check.py`) confirms the implementation follows project standards.

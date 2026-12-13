# Requirements verification questions — Module 4

## Question 1: Decimal amounts and the meal limit
When comparing a claim amount to the meal limit, should we treat ₹2500.00 as equal to ₹2500, or should floating-point precision matter?

**Options:**
- A. Treat them as equal (compare as floats directly, the natural Python behavior)
- B. Round to the nearest rupee before comparing
- C. Use decimal arithmetic for exact comparison
- D. Other (please describe)

**Recommended:** A — The tests use plain float comparison (`amount=2500` passes when limit is `2500.0`), and the docstring says the amount is "rupees, a number", which Python treats as a float.

**Reasoning:** Floating-point comparison is sufficient for currency in the hundreds or thousands of rupees. The tests confirm this approach.

[Answer]: A

---

## Question 2: What counts as "extra spaces" in vendor names?
The rule says vendors match "ignoring capitals and extra spaces". Should we:

**Options:**
- A. Normalize all whitespace (tabs, multiple spaces, leading/trailing) to single spaces
- B. Only collapse multiple consecutive spaces to single spaces
- C. Remove all whitespace entirely
- D. Other (please describe)

**Recommended:** A — `"Cafe  Aroma "` (double space, trailing space) should match `"CAFE AROMA"`. Normalizing means: strip leading/trailing whitespace, then collapse any sequence of whitespace to a single space.

**Reasoning:** The test shows `"Cafe  Aroma "` matching `"CAFE AROMA"`, which requires handling both extra internal spaces and trailing spaces.

[Answer]: A

---

## Question 3: Date comparison for the deadline
The docstring says "30 days passes, 31 fails". Should we calculate the age as:

**Options:**
- A. `(today - expense_date).days` where 30 passes and 31 fails
- B. `today - expense_date <= timedelta(days=30)`
- C. Other (please describe)

**Recommended:** A and B are equivalent. Use B for clarity: `(today - expense_date).days <= max_age_days`.

**Reasoning:** The test expects `expense_date="2026-11-09"` with `today=2026-12-09` to pass (exactly 30 days), and `"2026-11-08"` to fail (31 days). This is a simple day count.

[Answer]: B

---

## Question 4: Multiple earlier claims with the same vendor and date
If `earlier_claims` contains two entries with the same vendor and date, does that change how we detect a duplicate?

**Options:**
- A. No, we still just check if the new claim's (vendor, date) is in the set
- B. Yes, we should count occurrences
- C. Other (please describe)

**Recommended:** A — The rule is "is this a duplicate?" not "how many times has this been filed?" A set naturally handles multiple identical entries.

**Reasoning:** The requirement is to refuse duplicates. Whether the employee filed the same receipt twice before doesn't change whether this new claim is a duplicate.

[Answer]: A

---

## Question 5: Order of refusal when multiple rules fail
The test `test_a_duplicate_wins_over_the_deadline` expects that when both FIN-008 (duplicate) and FIN-003 (deadline) fail, the decision is refused with `decided_by="FIN-008"`. Should we:

**Options:**
- A. Check all three rules, then pick the first refusal in the order: FIN-008, then FIN-003
- B. Check rules in order and stop at the first failure
- C. Other (please describe)

**Recommended:** A — We always check all three rules (the return structure has a check for each), but when deciding which refusal wins, FIN-008 (duplicate) takes precedence over FIN-003 (deadline).

**Reasoning:** The docstring lists the rules in order (FIN-001, FIN-003, FIN-008), and the test shows that duplicate wins. We build all three checks, but the decision logic picks the strongest refusal.

[Answer]: A

---

## Question 6: When the grade has no limit in the rules
If the employee's grade is not in `rules["meal_limit"]` (for example, an empty string or a grade like "4"), the docstring says this goes to manager review. Should we:

**Options:**
- A. Mark FIN-001 as `passed=False` and set decision to "manager_review"
- B. Mark FIN-001 as `passed=True` (since we can't say it failed) and set decision to "manager_review"
- C. Other (please describe)

**Recommended:** A — If we can't confirm the claim passes the limit check, then the check didn't pass. This is clearer for the manager reviewing it.

**Reasoning:** The check's purpose is to confirm the amount is within the limit. If we don't know the limit, we can't confirm that.

[Answer]: A

---

## Assumptions

1. The `rules` dictionary always has the structure shown in the tests: `{"meal_limit": {grade: amount, ...}, "max_age_days": int}`.
2. The `expense_date` in the claim is always a valid YYYY-MM-DD string that can be parsed to a date.
3. The `earlier_claims` list contains dictionaries with at least `"vendor"` and `"expense_date"` keys.
4. All amounts are non-negative numbers.
5. The `today` parameter is always a valid `datetime.date` object.

If any of these assumptions are wrong, please let me know.

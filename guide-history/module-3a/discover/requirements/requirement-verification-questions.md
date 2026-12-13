# Requirement Verification Questions - Module 3a

## Question 1: Error handling for missing asker
When the tool is called with no `asker_id` in the request meta, what error should it raise?

A. ValueError with message "Missing asker_id"
B. RuntimeError with message "No asker provided"
C. Any exception that mentions "asker" in the message (as the test checks)
D. Other (please describe)

**Recommended:** C - The test only checks that the error message contains "asker" (case-insensitive), so any exception type works as long as the message is clear.

[Answer]: C

## Question 2: Handling unknown employee IDs
When an employee ID in the meta doesn't exist in employees.csv, should the tool:

A. Return an empty list (they have no claims)
B. Raise an error saying the employee doesn't exist
C. Log a warning and return empty list
D. Other (please describe)

**Recommended:** A - The test expects an empty list for unknown employees (E999). This is cleaner than raising errors for valid calls where someone just hasn't filed claims yet.

[Answer]: A

## Question 3: CSV reading approach
How should the tool read expense_claims.csv?

A. Load the CSV once at server startup and cache it in memory
B. Read the CSV file fresh on each tool call
C. Use pandas for robust CSV handling
D. Other (please describe)

**Recommended:** B - Read fresh each time. The server restarts for each message (per mcp_runtime.py), and we're only dealing with 6 test claims, so simplicity wins over caching. Use Python's standard csv.DictReader to avoid adding pandas.

[Answer]: B

## Question 4: Date format validation
Should the tool validate that expense_date and submitted_on are valid dates?

A. Yes, parse and validate dates, raising errors for invalid formats
B. No, return them as strings from the CSV exactly as they are
C. Parse dates to ensure they're valid, but still return them as YYYY-MM-DD strings
D. Other (please describe)

**Recommended:** B - Return dates as-is from the CSV. The test data is clean, and the tool's job is to filter claims by employee, not validate data quality. The handbook tool follows this pattern (returns strings directly).

[Answer]: B

## Question 5: Amount field format
The description says "amounts in rupees." Should the tool:

A. Return amounts as strings exactly from CSV (e.g. "4200")
B. Return amounts as integers (e.g. 4200)
C. Return amounts as floats (e.g. 4200.0)
D. Other (please describe)

**Recommended:** B - Return as integers. The test data has whole numbers, and Indian rupees typically don't have decimal precision in expense systems. The CSV reader gives strings, so we'll convert with int().

[Answer]: B

## Question 6: Fields to include
Should the tool return all fields from expense_claims.csv, or only some?

A. All fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
B. Only fields the test checks: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on
C. A minimal set: claim_id, expense_date, amount, status
D. Other (please describe)

**Recommended:** A - Return all fields. The test checks for 8 specific fields, which includes all except decided_by. However, returning everything is more useful (decided_by matters for approved claims) and costs nothing. We'll include all 9 fields.

[Answer]: A

---

## Assumptions

1. **CSV file location:** The expense_claims.csv is at `data/expense_claims.csv` relative to the project root (confirmed by reading test data).

2. **CSV format is stable:** The CSV has a header row, uses commas as delimiters, and follows standard CSV escaping rules.

3. **Employee ID matching is exact:** We filter claims where `employee_id == asker_id` exactly (case-sensitive string match).

4. **"Newest first" means by expense_date:** Sort by the `expense_date` column descending (most recent expense first). If dates tie, maintain CSV order.

5. **Empty result is valid:** An employee with no claims gets an empty JSON array `[]`, not null or an error.

6. **Logging level:** Use logger.info() for the tool call (matching the handbook tool's pattern), not debug or warning.

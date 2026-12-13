# Execution Plan - Module 3a

## Files to Change

### 1. finnacle_mcp_server/server.py
**What:** Add the `get_my_expense_claims` tool after the `search_handbook` tool (after line 42, the comment that says "Module 3a: add the get_my_expense_claims tool below this line").

**Changes:**
1. Import `csv` from Python standard library at the top
2. Import `Path` from `pathlib` to construct the CSV file path
3. Create `GetMyExpenseClaimsInput(BaseModel)` with no fields (empty class body or just `pass`)
4. Create the `get_my_expense_claims()` function decorated with `@mcp.tool()`
5. Inside the function:
   - Get asker_id from meta using `getattr(ctx.request_context.meta, "asker_id", None)`
   - If None, raise ValueError("No asker provided")
   - Read `data/expense_claims.csv` using csv.DictReader
   - Filter claims where `employee_id == asker_id`
   - Convert `amount` field from string to int for each claim
   - Sort by `expense_date` descending
   - Return JSON using `json.dumps()`
   - Log the call with `logger.info()`

**Why:** This is the only file that needs to change. The MCP server already has the pattern to follow (search_handbook), and mcp_runtime.py already passes asker_id in the meta.

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` has 7 tests that cover:
- Tool exists in the MCP server's tool list
- Employee sees only their own claims (E017 → EXP-0033)
- Claims come newest first (E012 → EXP-0031, EXP-0027)
- Each claim has all required fields with correct date format
- Tool has zero inputs (empty inputSchema)
- Call without asker fails with error mentioning "asker"
- Unknown employee gets empty list (E999 → [])

We will run these tests to verify the implementation.

## Verification Commands

1. `uv run pytest tests/test_module3a.py` - All 7 tests pass
2. `uv run tools_check.py --as E017` - Lists EXP-0033 only
3. `uv run tools_check.py --as E012` - Lists EXP-0031 and EXP-0027 (in that order)
4. `uv run check.py` - All existing checks still pass

## What We Will NOT Do

- Change mcp_runtime.py (already handles meta correctly)
- Change tests/test_module3a.py (locked test file)
- Change data/expense_claims.csv or data/employees.csv (given data)
- Add pandas or any new dependencies (use standard library csv module)
- Add authentication or session management (desk handles this)
- Validate date formats or data quality (return CSV data as-is)
- Cache CSV data in memory (read fresh each call, server restarts per message)
- Add a separate employee lookup or validation (unknown employees just get empty list)

## Work Units

This is one small unit of work:
1. Add one tool function to server.py with its input model and CSV reading logic

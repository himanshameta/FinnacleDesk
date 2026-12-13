# Requirements - Module 3a: get_my_expense_claims Tool

## Goal
Add the `get_my_expense_claims` tool to the MCP server so an AI agent can retrieve an employee's expense claims. The tool enforces privacy: an employee sees only their own claims, never someone else's, because the system (not the AI model) provides the caller's identity.

## Functional Requirements

### FR1: Tool retrieves employee's own claims only
The tool returns a JSON array of expense claims for the employee whose ID is in `ctx.request_context.meta.asker_id`. Each claim includes all CSV fields: claim_id, employee_id, expense_date, vendor, category, amount (as integer rupees), status, decided_by, and submitted_on (dates as YYYY-MM-DD strings). Claims are sorted by expense_date descending (newest first).

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_claims_come_newest_first` verifies E012's claims are ordered EXP-0031, EXP-0027.

### FR2: Tool has zero input parameters
The tool accepts no arguments. The model cannot specify an employee ID. This is enforced by a Pydantic model with no fields (like `class GetMyExpenseClaimsInput(BaseModel): pass`).

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` checks the tool's inputSchema has no properties.

### FR3: Tool reads asker from request meta, not arguments
The tool calls `getattr(ctx.request_context.meta, "asker_id", None)` to get who is asking. The meta is an object attribute, not a dictionary key. If asker_id is None, the tool raises an exception with "asker" in the message.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` verifies the error message contains "asker" (case-insensitive).

### FR4: Unknown employees get empty list
If the asker_id doesn't match any employee_id in expense_claims.csv, return an empty JSON array `[]`.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` verifies E999 returns `[]`.

### FR5: Tool has correct description for the AI model
The tool's docstring describes what it returns, the format of each field (dates as YYYY-MM-DD, amounts in rupees as integers), and that it takes no input. This helps the model decide when to call it.

**Test:** Manual review of the docstring against the module prompt's requirements.

## Guardrails

### G1: Privacy - Identity comes from system, never from model
The employee ID is read from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` sets from the authenticated session. The model writes the tool's arguments, but the tool has no arguments. This prevents the model from naming an employee, so it cannot accidentally leak another person's claims.

**How enforced:** Pydantic model with zero fields (FR2) and reading asker from meta (FR3).

**Test:** `test_the_tool_takes_no_inputs` confirms the model has no way to specify an employee. `test_an_employee_sees_only_their_own_claims` confirms filtering works.

### G2: MCP protocol integrity - Log to stderr only
The MCP server communicates over stdout. Any print() or stdout logging breaks the JSON-RPC protocol. The tool uses Python's logger, which the server configures to write to stderr.

**How enforced:** Use `logger.info()` and `logger.error()` only. Never call print().

**Test:** `uv run pytest tests/test_module3a.py` - if the tool printed to stdout, the MCP session would fail and all tests would error.

### G3: Fail safely when asker is missing
If `ctx.request_context.meta.asker_id` is None (the desk didn't set it), the tool raises an exception instead of returning all claims or an empty list. This prevents data leaks from misconfiguration.

**How enforced:** Check `if asker_id is None: raise ValueError("No asker provided")` before reading CSV.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the tool fails with an error.

## Implementation Constraints

- **File changes:** Only `finnacle_mcp_server/server.py` changes. The locked test file, mcp_runtime.py, and data files stay as-is.
- **Library versions:** mcp 1.30.0 as pinned in pyproject.toml.
- **CSV reading:** Use Python's standard `csv.DictReader` on each call. Read `data/expense_claims.csv` relative to the project root (where the server runs).
- **Data types:** Return amounts as integers. Return dates and other fields as strings from CSV.
- **Sorting:** Sort by expense_date descending. Python's `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`.

## Success Criteria

1. `uv run pytest tests/test_module3a.py` - all 7 tests pass
2. `uv run tools_check.py --as E017` - prints EXP-0033, no other employee's claims
3. `uv run tools_check.py --as E012` - prints EXP-0031 and EXP-0027 only
4. `uv run check.py` - all checks pass (the tool doesn't break existing functionality)

# Code Generation Plan - Module 3a

## Steps

### Step 1: Add imports to server.py
- [x] Add `import csv` to the imports section at the top of server.py
- [x] Add `from pathlib import Path` to the imports section

**Why:** We need csv.DictReader to read the CSV file, and Path to construct the file path relative to the project root.

### Step 2: Create the input validation model
- [x] After the existing `SearchHandbookInput` class, add `GetMyExpenseClaimsInput(BaseModel)` with an empty body (just `pass`)

**Why:** FastMCP requires a Pydantic model for input validation. An empty model enforces zero inputs, preventing the AI model from specifying an employee ID.

### Step 3: Write the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] Write docstring describing: what it returns (JSON list of claims), field formats (dates YYYY-MM-DD, amounts as integer rupees), and that it takes no input

**Why:** The @mcp.tool() decorator registers the function as an MCP tool. The docstring is what the AI model sees, so it must be clear and complete. Context parameter gives access to request_context.meta.

### Step 4: Get and validate the asker
- [x] Inside the function, call `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Add check: `if asker_id is None: raise ValueError("No asker provided")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** We read the asker from meta (set by the desk, not the model). We must fail if asker is missing (security: don't return all claims). Logging helps trace who's using the tool.

### Step 5: Read and filter the CSV
- [x] Construct path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read: `with open(csv_path, "r", encoding="utf-8") as f: reader = csv.DictReader(f)`
- [x] Filter: `claims = [row for row in reader if row["employee_id"] == asker_id]`

**Why:** Path(__file__).parent is finnacle_mcp_server/, so .parent.parent is the project root where data/ lives. DictReader gives us each row as a dictionary. We filter to only the asker's claims for privacy.

### Step 6: Convert amount to integer
- [x] For each claim, convert: `claim["amount"] = int(claim["amount"])`

**Why:** CSV reader gives strings. The requirements say amounts are integer rupees. We convert for clean JSON output.

### Step 7: Sort by date descending
- [x] Sort: `claims.sort(key=lambda c: c["expense_date"], reverse=True)`

**Why:** "Newest first" means sort by expense_date descending. String comparison works for YYYY-MM-DD format.

### Step 8: Return JSON
- [x] Return: `return json.dumps(claims, ensure_ascii=False)`

**Why:** MCP tools return strings. json.dumps() converts the list to JSON. ensure_ascii=False preserves Unicode characters in vendor names.

### Step 9: Run all tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027
- [x] Run `uv run check.py` and verify all checks pass

**Why:** These commands verify the tool works correctly, filters by employee, sorts newest first, and doesn't break existing functionality.

## Completion Criteria

All checkboxes above are ticked, and all test commands show passing output.

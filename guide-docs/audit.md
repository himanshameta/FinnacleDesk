# G.U.I.D.E. Audit Trail - Module 3a

## Start, 2026-12-13T10:15:48Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing code: the MCP server with its `search_handbook` tool, the test suite that calls tools through MCP, and the claims and employee data files. Created `guide-docs/` structure for the workflow.

**Decision:** Starting G.U.I.D.E. workflow. Next stage is Requirements (Discover).

## Requirements (Discover), 2026-12-13T10:22:50Z
**Student said:** "proceed"
**Done:** Moving to Requirements stage - will create questions file and requirements document.
**Decision:** Proceeding to write requirement verification questions.

## Requirements (Discover) - Answers received, 2026-12-13T10:33:52Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Received answers - all match recommendations (C, A, B, B, B, A). Writing requirements.md now.
**Decision:** Creating requirements document with approved answers.

## Requirements (Discover) - Approved, 2026-12-13T10:36:04Z
**Student said:** "proceed"
**Done:** Requirements document approved. Covers all 4 checklist items (privacy filter, zero inputs, meta-based identity, error on missing asker) with functional requirements, guardrails, and test methods.
**Decision:** Moving to Execution Plan stage.

## Execution Plan (Discover) - Approved, 2026-12-13T10:39:25Z
**Student said:** "proceed"
**Done:** Execution plan approved. Only server.py changes, adding one tool with CSV reading, filtering, and sorting. Given files and locked tests unchanged.
**Decision:** Moving to Code Generation Plan stage (Build phase).

## Code Generation Plan (Build) - Approved, 2026-12-13T10:45:15Z
**Student said:** "proceed"
**Done:** Code generation plan approved. 9 steps: imports, Pydantic model, tool function with docstring, asker validation, CSV reading/filtering, amount conversion, sorting, JSON return, and test verification.
**Decision:** Writing code now.

## Code and Test Run (Build) - Complete, 2026-12-13T10:51:56Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3a: the claims tool"."
**Done:** Added get_my_expense_claims tool to server.py. All 7 tests pass. E017 sees only EXP-0033, E012 sees EXP-0031 and EXP-0027 (newest first). All 8 check.py verifications pass. Tool has zero inputs, reads asker from meta, logs to stderr only.
**Decision:** Updating guide-state.md and audit.md, then staging files and checking for keys before commit.

## Finish (Deploy), 2026-12-13T10:52:36Z
**Student said:** (commit request included above)
**Done:** Key check found no keys in staged files. Committed 7 files (1 modified, 6 added): server.py with the tool, and all guide-docs files. Commit hash 55389f2.
**Decision:** Module 3a complete.

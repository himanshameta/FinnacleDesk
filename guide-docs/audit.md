# Module 4 audit trail

## Start, 2026-12-13T15:07:16Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the given files and the locked tests to understand the task.
**Decision:** Starting Module 4 from the beginning.

## Requirements, 2026-12-13T15:08:08Z
**Student said:** "proceed"
**Done:** Created requirement verification questions covering float comparison, vendor normalization, date calculation, duplicate handling, refusal precedence, and missing grade limits.
**Decision:** Waiting for answers to the six questions.

## Requirements, 2026-12-13T15:20:58Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Wrote requirements.md defining the goal, five functional requirements (the three rules, decision logic, and return structure), three guardrails (pure function, safe from prompt injection, conservative on approval), and how each requirement will be tested.
**Decision:** Waiting for approval of requirements.

## Execution Plan, 2026-12-13T15:28:49Z
**Student said:** "proceed"
**Done:** Wrote execution-plan.md listing the one file to change (claim_rules.py with nine implementation steps), the four test commands to run, and what we will not do.
**Decision:** Waiting for approval of execution plan.

## Code Generation Plan, 2026-12-13T15:31:40Z
**Student said:** "proceed"
**Done:** Wrote code-generation-plan.md with 13 checkboxed steps: helper function for vendor normalization, build duplicate set, parse dates, implement the three rule checks, determine decision logic, return result, and run all four test commands.
**Decision:** Waiting for approval of code generation plan.

## Code and Test Run, 2026-12-13T15:35:54Z
**Student said:** "proceed"
**Done:** Implemented decide_claim() with helper function _normalize_vendor(), the three rule checks (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate), decision logic, and return structure. All tests pass: 11/11 module tests in 0.18s, 43/43 all tests in 49.97s, integration test approved with AUTO-001, 8/8 check.py lines pass.
**Decision:** Waiting for student to run done checks and approve for Finish stage.

## Code and Test Run, 2026-12-13T15:48:30Z
**Student said:** "proceed"
**Done:** Presented the Code and Test Run checklist with all four items PASS and quoted output.
**Decision:** Waiting for student's done checks and approval for Finish.

## Finish, 2026-12-13T15:50:09Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 4: deciding a claim in code"."
**Done:** Preparing Finish stage: updating guide-state.md and audit.md, then staging files and checking for keys.
**Decision:** Proceeding to stage files and commit.

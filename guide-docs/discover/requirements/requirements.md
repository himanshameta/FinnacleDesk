# Requirements: Module 1 - Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send user questions to Google's Gemini API and return the answer with accurate token usage data. The function must handle transient failures with automatic retries and report reliable cost data to LangSmith.

## Functional Requirements

### FR1: Send question to Gemini
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` (already set to "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return answer with accurate token counts
Extract and return:
- `reply`: the response's `.text` attribute, or `""` if missing or empty
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, and `total_tokens` read from the response's `usage_metadata.prompt_token_count`, `candidates_token_count`, and `total_token_count`
- `duration`: total seconds elapsed from start to finish, including all retries and waits

Token counts must be read from Gemini's response, never estimated or invented. LangSmith calculates costs from these numbers.

**Tests:** 
- `test_it_returns_the_answer()` checks the reply text
- `test_it_returns_the_real_token_counts()` verifies the three token counts come from the response
- `test_it_reports_how_long_the_call_took()` checks duration is a non-negative number

### FR3: Retry on failure
If `generate_content()` raises any exception, retry up to 3 attempts total. Use tenacity with:
- `stop_after_attempt(3)`: maximum 3 calls to Gemini
- `wait_exponential(multiplier=1, min=1, max=4)`: wait 1 second before retry 1, 2 seconds before retry 2, capped at 4 seconds

After 3 failed attempts, raise `GeminiAPIError("Gemini unavailable after 3 attempts")`.

**Tests:**
- `test_a_failure_is_retried()` verifies a single failure triggers one retry
- `test_it_gives_up_after_three_attempts()` confirms exactly 3 attempts are made before giving up

### FR4: Preserve LangSmith tracing
Keep the existing `@traceable` decorator line unchanged. It wraps the entire function and sends token counts and cost to LangSmith using the `usage_metadata` dict in the return value.

**Test:** Manual verification in success criteria - LangSmith dashboard shows the call with accurate token counts and cost.

## Guardrails

### G1: API key security
The API key is read from the `GEMINI_API_KEY` environment variable (loaded from `.env`). The key must never be:
- Printed to stdout or stderr
- Written to any file (code, logs, or documents)
- Logged at any level
- Included in error messages

**How enforced:** The key is only referenced as `os.getenv("GEMINI_API_KEY")` and passed directly to `genai.Client()`. No logging or output statements touch it.

**Test:** At Finish stage, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files. Output must be empty (no files contain key patterns).

### G2: No modification of given code
Only the body of `call_gemini()` in `gemini_client.py` may be changed. These must remain unchanged:
- The imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` line in `gemini_client.py`
- All other files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py`
- Library versions in `pyproject.toml`

**How enforced:** Code review and git diff verification. Only `gemini_client.py` appears in the commit.

**Test:** Manual review of changed files before commit.

### G3: Accurate token reporting
Token counts must come from `response.usage_metadata`, never from estimation, calculation, or hardcoded values. This ensures LangSmith cost tracking is accurate.

**How enforced:** Direct assignment from response attributes to return dict. No arithmetic or fallback values.

**Test:** `test_it_returns_the_real_token_counts()` explicitly checks that counts match the response's `usage_metadata` values.

## Success Criteria

All three checks must pass with real output:

1. **Unit tests pass**: `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. **CLI works with real Gemini**: `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply and shows token counts > 0 in usage field
3. **All system checks pass**: `uv run check.py` - every line shows PASS, including the Gemini API check

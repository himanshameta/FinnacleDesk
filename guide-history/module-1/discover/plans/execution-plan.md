# Execution Plan: Module 1 - Gemini API Call

## Files to Change

### 1. `gemini_client.py` (MODIFY)
Replace the `raise NotImplementedError` in the body of `call_gemini()` with the implementation.

**What changes:**
- Add a helper function decorated with `@retry` from tenacity to handle the retry logic
- Capture start time before calling the helper
- Call `genai.Client()` with the API key from environment
- Call `client.models.generate_content()` with model, contents, and config
- Extract the reply text (or "" if missing) from the response
- Extract the three token counts from `response.usage_metadata`
- Calculate duration from start to end
- Return the dict with reply, usage_metadata, and duration
- If all retries fail, raise `GeminiAPIError`

**What stays unchanged:**
- All imports at the top
- `MODEL_NAME` constant
- `GeminiAPIError` class definition
- The `@traceable` decorator line above `call_gemini()`
- The function signature and docstring

## Files That Will NOT Change

- `handler.py` - already correctly calls `call_gemini()` and handles `GeminiAPIError`
- `main.py` - the FastAPI server routes
- `ask.py` - the CLI tool
- `check.py` - the validation script
- `ui/` - the chat interface files
- `tests/test_module1.py` - locked test file
- `pyproject.toml` - dependencies and versions are correct
- `.env` - contains keys, we only read from it

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` has complete coverage:
- Basic answer return
- Token count extraction
- Request parameters (model, contents, config)
- Duration measurement
- Single retry on failure
- Give up after 3 attempts
- Live API test (skipped unless `RUN_LIVE=1`)

If additional tests are desired, they would go in a new file like `tests/test_module1_extra.py`.

## Tests to Run

After implementation, run these in order:

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: 6 passed, 1 skipped (the live test)
   
2. **Live CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON output with reply text and usage showing token counts > 0

3. **Full system check:** `uv run check.py`
   - Expected: All 7 checks PASS

4. **Chat endpoint test:** `POST http://127.0.0.1:8000/api/chat` with test message
   - Expected: Response with reply, steps, and usage fields

## What We Will NOT Do

- Modify the retry parameters (they're specified: 3 attempts, exponential backoff 1-4 seconds)
- Add logging inside `call_gemini()` (handler.py already logs appropriately)
- Validate the API key format (let genai.Client handle that)
- Add error recovery beyond retries (after 3 attempts, we raise the error)
- Handle conversation history (that's for Module 3)
- Support image inputs (that's for Module 2)
- Add custom error types beyond `GeminiAPIError`
- Modify the @traceable decorator behavior

## Work Estimate

This is one small unit of work:
- One function body to implement (~20-30 lines)
- Using standard libraries already imported (genai, tenacity, time, os)
- Straightforward logic: call API, extract data, return dict
- Well-defined by tests and docstring

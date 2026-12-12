# Code Generation Plan: Module 1 - Gemini API Call

This plan implements the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py`.

## Step 1: Create the retry-decorated helper function
- [x] Define `_call_with_retry(message_text, system_instruction)` inside `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This helper contains the actual API call logic and will be retried automatically by tenacity

**Why a helper function:** Tenacity's @retry decorator needs to wrap the code that might fail. We use an inner function so the outer `call_gemini()` can capture the total duration (including retry waits) and maintain the @traceable decorator that LangSmith needs.

## Step 2: Create the Gemini client
- [x] Inside the helper, call `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] This reads the key from the environment (loaded from .env by the module's `load_dotenv()` at the top)

**Why here:** The client is created fresh for each call. If the key is missing or invalid, genai.Client will raise an exception that triggers a retry.

## Step 3: Configure and call generate_content
- [x] Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] This sends the question to Gemini with the desk's persona instruction

**Why this structure:** This matches the exact API pattern specified in the requirements and tested by `test_it_sends_the_question_and_the_instruction()`.

## Step 4: Extract the reply text
- [x] Get the text: `reply = getattr(response, "text", "")`
- [x] This safely extracts the answer, returning "" if the text attribute is missing

**Why getattr with default:** Some responses might not have a text attribute (empty responses, errors). The docstring specifies returning "" in that case.

## Step 5: Extract token counts from usage_metadata
- [x] Get the metadata object: `usage = response.usage_metadata`
- [x] Read the three counts: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Build the return dict: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`

**Why these exact fields:** LangSmith's @traceable decorator looks for `usage_metadata` in the return value and uses these token counts to calculate cost. Never estimate or invent them.

## Step 6: Implement the outer function logic
- [x] Capture start time: `start_time = time.time()`
- [x] Call the helper inside a try block: `reply, usage_metadata = _call_with_retry(message_text, system_instruction)`
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the dict: `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

**Why measure at this level:** The duration must include all retry attempts and waits, showing the real time the user experiences.

## Step 7: Handle retry exhaustion
- [x] Catch tenacity's `RetryError` exception (raised when all 3 attempts fail)
- [x] Raise `GeminiAPIError("Gemini unavailable after 3 attempts")`

**Why RetryError:** When tenacity exhausts all retries, it wraps the last exception in a RetryError. We catch that and convert it to our custom GeminiAPIError that handler.py expects.

## Step 8: Handle any other exceptions
- [x] Catch any other `Exception` (unexpected errors outside the retry logic)
- [x] Raise `GeminiAPIError("Unexpected error calling Gemini")`

**Why catch-all:** If something goes wrong outside the retry logic (like a programming error), we still want to raise GeminiAPIError so handler.py can provide a friendly message.

## Verification After Implementation

Before marking this stage complete, verify:
- The @traceable decorator line is unchanged
- No code prints, logs, or writes the API key
- The function signature and docstring are unchanged
- All imports at the top are unchanged
- MODEL_NAME and GeminiAPIError class are unchanged

# Requirements Verification Questions - Module 1

## Question 1: Empty response handling
When Gemini returns a response but the text is empty or missing, should we:

**A.** Return an empty string "" for the reply field (recommended - simple and matches the docstring)
**B.** Return a default message like "No response received"
**C.** Raise GeminiAPIError as if the call failed
**D.** Other (please describe)

**Recommended:** A
**Reason:** The docstring specifies returning "" if there is no text. The handler can decide how to present this to the user.

**[Answer]:** A

---

## Question 2: What exceptions should trigger a retry?
When Gemini's generate_content() raises an exception, should we retry on:

**A.** All exceptions (recommended - resilient to any transient issue)
**B.** Only specific error types like network errors or 503 responses
**C.** Only RuntimeError (since that's what the test uses)
**D.** Other (please describe)

**Recommended:** A
**Reason:** The goal is reliability. Any exception could be transient (network hiccup, rate limit, overload). After 3 tries we give up anyway.

**[Answer]:** A

---

## Question 3: Response duration calculation
The function must return how long the call took. Should this duration include:

**A.** Only successful call time (the final attempt that worked)
**B.** Total time including all retries and waits (recommended - shows real user-facing latency)
**C.** Only the API call time, not the retry waits
**D.** Other (please describe)

**Recommended:** B
**Reason:** The user waits for all retries. The desk should report the real end-to-end time.

**[Answer]:** B

---

## Question 4: GeminiAPIError message content
When all 3 attempts fail, what message should GeminiAPIError contain?

**A.** A generic message like "Gemini unavailable after 3 attempts" (recommended - safe, no internal details)
**B.** The last exception's details
**C.** A list of all three exceptions
**D.** Other (please describe)

**Recommended:** A
**Reason:** handler.py already provides the friendly user message. The error just needs to signal failure. Keeping it simple avoids leaking internal details.

**[Answer]:** A

---

## Question 5: LangSmith trace on failure
When all retries fail, should the @traceable decorator:

**A.** Record nothing (the exception propagates before we return)
**B.** Be inside the retry logic so each attempt is traced separately
**C.** Stay as given, wrapping the whole function (recommended - traces the final outcome)
**D.** Other (please describe)

**Recommended:** C
**Reason:** The instructions say to keep the @traceable line as it is. It will capture the exception and the metadata we provide.

**[Answer]:** C

---

## Assumptions

Based on the code I've read, I'm making these assumptions:

1. **API key validation**: We don't validate the key format; genai.Client will fail if it's wrong, and we'll retry and eventually raise GeminiAPIError.

2. **Response structure**: I assume the response object has a `.text` attribute and a `.usage_metadata` attribute with the three count fields, based on the test's SimpleNamespace mock.

3. **Timing precision**: I'll use `time.time()` for duration measurement with float precision. The handler rounds it to 2 decimals when displaying.

4. **Thread safety**: This function doesn't need locks or thread-local state. Each call is independent.

5. **Logging**: The logger is already configured in gemini_client.py. I won't add logging inside call_gemini() itself since the handler already logs at the appropriate level.

6. **Model name**: MODEL_NAME is already set to "gemini-3.5-flash-lite" and I won't change it.

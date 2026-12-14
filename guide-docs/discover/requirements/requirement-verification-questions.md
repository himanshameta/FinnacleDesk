# Module 5: Requirement Verification Questions

## Questions

### 1. Token format validation strictness
When checking a token's format, should `check_token()` accept any claim ID that starts with "EXP-" followed by digits, or should it enforce the exact pattern `EXP-` followed by exactly 4 digits (like `EXP-0035`)?

**Options:**
- A. Accept any `EXP-` followed by one or more digits (e.g., `EXP-1`, `EXP-12345` all valid)
- B. Enforce exactly 4 digits after `EXP-` (e.g., `EXP-0035` valid, `EXP-35` or `EXP-00035` invalid)
- C. Accept `EXP-` followed by digits, but also accept leading zeros being omitted (e.g., both `EXP-35` and `EXP-0035` valid)
- D. Other (please describe)

**Recommended:** A
**Why:** The tests use `EXP-0035` but don't test format strictness beyond "claim IDs look like EXP-0035". Being flexible with the number of digits is safer and matches the docstring's phrase "claim IDs look like EXP-0035" (describing the pattern, not prescribing exact length).

[Answer]: A


### 2. Expiry timestamp edge case
When `now` equals `expires_at` exactly, should the token be considered expired or still valid?

**Options:**
- A. Expired (now >= expires_at means expired)
- B. Still valid (only now > expires_at means expired)
- C. Other (please describe)

**Recommended:** A
**Why:** The test `test_an_expired_link_is_refused` explicitly checks that `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, meaning when now equals the expiry time, the token is expired.

[Answer]: A


### 3. Invalid token error details
When `check_token()` returns `("invalid", "", "")`, should the function distinguish between different types of invalidity (wrong format vs wrong signature) internally for logging, or simply treat all invalid cases the same?

**Options:**
- A. Treat all invalid cases identically; return the same tuple for any invalidity
- B. Add internal comments distinguishing the cases for future debugging
- C. Log different error types (but still return the same tuple)
- D. Other (please describe)

**Recommended:** A
**Why:** The contract specifies a single "invalid" outcome. Distinguishing internally adds complexity without user benefit, and the calling code in `approvals.py` already logs appropriately. Keep it simple.

[Answer]: A


### 4. Database transaction safety
The `record_decision()` function runs inside a transaction managed by `approvals.py`. Should it handle any database exceptions, or let them propagate to the caller?

**Options:**
- A. Let all exceptions propagate; the caller manages the transaction and handles errors
- B. Catch and log database errors, then re-raise them
- C. Catch specific errors (like constraint violations) and return False
- D. Other (please describe)

**Recommended:** A
**Why:** The function's contract says "approvals.py runs this inside its own transaction." The caller has a try/except block and handles ROLLBACK. Adding exception handling here would duplicate that logic and potentially hide errors.

[Answer]: A


### 5. Token validation order
When checking a token, what order should the validations happen: format, signature, expiry?

**Options:**
- A. Format first, then signature, then expiry (fail fast on cheap checks)
- B. Format first, then expiry, then signature (avoid expensive HMAC on expired tokens)
- C. Signature first (most important security check)
- D. Other (please describe)

**Recommended:** A
**Why:** Format checking is instant (regex/split), signature checking requires HMAC computation (more expensive), and we need the parsed expiry value from format validation anyway. Fail fast on malformed input before doing cryptographic work. The test for expired tokens shows we still parse and validate signature even on expired tokens (the test returns `("expired", "EXP-0035", "reject")`, not `("invalid", "", "")`), so we need signature validation before expiry checking.

[Answer]: A


## Assumptions

1. **Character encoding:** Token payloads are encoded as UTF-8 when computing HMAC signatures, as specified in the `sign()` docstring.

2. **Whitespace handling:** Tokens may have leading/trailing whitespace in practice (from copy-paste), so `check_token()` should strip it before validation. The test file doesn't explicitly test this, but `approvals.py` calls `.strip()` on tokens, suggesting this is expected behavior.

3. **Decision values:** Only "approve" and "reject" are valid decision values. Any other value in a token makes it invalid.

4. **Empty or None inputs:** Empty strings, None, or malformed inputs to `check_token()` return `("invalid", "", "")` without raising exceptions.

5. **Thread safety:** Since `record_decision()` uses a guarded UPDATE with `status = 'manager_review'` in the WHERE clause, two simultaneous clicks from different processes/threads will correctly handle race conditions through database-level locking.

6. **Signature case:** HMAC-SHA256 hex output should be lowercase (the test checks `all(c in "0123456789abcdef" for c in sign("a", KEY))`).

# Module 5: Requirements

## Goal
Implement four functions in `links.py` that create and validate cryptographically signed approval links, and record manager decisions exactly once even under concurrent access.

## Functional Requirements

### FR1: Cryptographic signature generation
`sign(payload, key)` computes an HMAC-SHA256 signature over the payload string using the provided key, returning 64 lowercase hexadecimal characters.

**Test:** The signature for "EXP-0035.approve.1800172800" with a 32-byte key of all 'k' characters equals "c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c". Different payloads or keys produce different signatures. Output contains only characters 0-9 and a-f.

### FR2: Token creation
`make_token(claim_id, decision, expires_at, key)` builds a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts concatenated with dots.

**Test:** A token starts with "EXP-0035.approve." and has exactly three dots. Parsing and validating the token returns "ok" with the original claim_id and decision.

### FR3: Token format validation
`check_token(token, key, now)` validates that a token has the correct structure: `EXP-` followed by digits, then a dot, then "approve" or "reject", then a dot, then digits (the expiry), then a dot, then 64 hexadecimal characters (the signature). Tokens not matching this format return `("invalid", "", "")`.

**Test:** Empty strings, tokens with wrong number of parts, tokens with non-hex signatures, and tokens with invalid decision values all return `("invalid", "", "")`.

### FR4: Signature verification
`check_token()` recomputes the signature from the token's first three parts and compares it to the provided signature using `hmac.compare_digest()`. A mismatch returns `("invalid", "", "")`.

**Test:** Changing any character in the claim ID, decision, expiry, or signature makes the token invalid. A token signed with a different key is refused.

### FR5: Expiry validation
`check_token()` treats a token as expired when `now >= expires_at`. An expired token with a valid signature returns `("expired", claim_id, decision)`.

**Test:** A token with `expires_at = NOW - 1` checked at `now = NOW` returns "expired". A token with `expires_at = NOW` checked at `now = NOW` returns "expired".

### FR6: Successful validation
When a token has valid format, correct signature, and `now < expires_at`, `check_token()` returns `("ok", claim_id, decision)`.

**Test:** A well-formed token signed with the correct key and not yet expired returns `("ok", "EXP-0035", "approve")`.

### FR7: First-click-wins decision recording
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by` to 'manager' only if the claim's current status is 'manager_review'. It returns True if the update changed a row (this click was first), False otherwise (already decided).

**Test:** The first call to `record_decision()` for a claim with status 'manager_review' returns True and updates the status. A second call returns False and changes nothing. A call for a claim not in 'manager_review' status returns False.

## Guardrails

### G1: Timing-safe signature comparison
Signatures are compared using `hmac.compare_digest()`, never with `==` or other string comparison. This prevents timing attacks where an attacker measures how long comparison takes to guess correct signature bytes.

**Enforcement:** Use `hmac.compare_digest(computed_signature, provided_signature)` in `check_token()`. Code review confirms no use of `==` for signature comparison.

**Test:** Code inspection of `check_token()` shows `hmac.compare_digest()` is used.

### G2: Atomic decision recording
The decision is recorded with one UPDATE statement whose WHERE clause includes `status = 'manager_review'`. No separate read-then-write logic. The database row count determines if this was the first click.

**Enforcement:** `record_decision()` executes `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` and checks `cursor.rowcount == 1`.

**Test:** Two calls to `record_decision()` in rapid succession both complete, but only the first returns True and modifies the database. The database shows the first decision's status.

### G3: No transaction commit in record_decision
`record_decision()` does not call `conn.commit()`. The caller (`approvals.py`) manages the transaction and handles COMMIT or ROLLBACK.

**Enforcement:** `record_decision()` contains no calls to `commit()` or `rollback()`.

**Test:** Code inspection confirms no `commit()` call. Integration test in `approvals.py` verifies the transaction is managed by the caller.

### G4: Safe error handling
Invalid inputs to `check_token()` (None, empty strings, malformed tokens) return `("invalid", "", "")` without raising exceptions. Database errors from `record_decision()` propagate to the caller.

**Enforcement:** `check_token()` wraps format parsing in checks that return early on invalid input. `record_decision()` has no try/except blocks.

**Test:** `check_token("", KEY, NOW)` returns `("invalid", "", "")`. `check_token("nonsense", KEY, NOW)` returns `("invalid", "", "")`.

## Success Criteria

The module passes when:
1. `uv run pytest tests/test_module5.py` - all tests pass
2. `uv run pytest` - all earlier module tests still pass
3. `uv run approvals.py list` shows a waiting claim with Approve and Reject links
4. `uv run approvals.py decide "<approve_link>"` prints "Decision recorded: approved", and repeating the command prints "Decision already recorded"
5. `uv run check.py` - all checks pass

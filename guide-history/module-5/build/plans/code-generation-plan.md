# Module 5: Code Generation Plan

## Step 1: Add import statements
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py`

## Step 2: Implement sign() function
- [x] Replace the `raise NotImplementedError` in `sign()`
- [x] Encode the payload as UTF-8 bytes
- [x] Compute HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hex digest as lowercase (`.hexdigest()`)

## Step 3: Implement make_token() function
- [x] Replace the `raise NotImplementedError` in `make_token()`
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

## Step 4: Implement check_token() function - format validation
- [x] Replace the `raise NotImplementedError` in `check_token()`
- [x] Strip whitespace from the token
- [x] Handle None or empty token: return `("invalid", "", "")`
- [x] Split token by `.` and verify it has exactly 4 parts
- [x] Parse the parts: claim_id, decision, expires_at_str, provided_signature
- [x] Validate claim_id matches pattern `EXP-\d+` using regex
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expires_at_str contains only digits and convert to int
- [x] Validate provided_signature is exactly 64 hexadecimal characters

## Step 5: Implement check_token() function - signature verification
- [x] Build the payload from the first three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute the expected signature: `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(computed_signature, provided_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 6: Implement check_token() function - expiry check
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If not expired, return `("ok", claim_id, decision)`

## Step 7: Implement record_decision() function
- [x] Replace the `raise NotImplementedError` in `record_decision()`
- [x] Execute UPDATE with guarded WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor from the execute result
- [x] Check `cursor.rowcount == 1` to determine if this was the first click
- [x] Return `True` if rowcount is 1, `False` otherwise

## Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py -v` and verify all tests pass
- [x] Run `uv run pytest` and verify all earlier module tests still pass
- [x] Run `uv run check.py` and verify all checks pass

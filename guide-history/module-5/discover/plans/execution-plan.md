# Module 5: Execution Plan

## Files to change

### 1. `links.py` (modify)
Fill in the four empty functions:
- `sign()` - compute HMAC-SHA256 signature
- `make_token()` - build token string from parts
- `check_token()` - validate token format, signature, and expiry
- `record_decision()` - atomic UPDATE with first-click-wins logic

Add imports at the top: `hmac`, `hashlib`, and `re` (for token format validation).

## Tests to run

### Module 5 tests
Run `uv run pytest tests/test_module5.py -v` to verify all locked tests pass:
- `test_the_signature_is_hmac_sha256_in_hex`
- `test_a_good_link_works`
- `test_a_changed_letter_is_refused`
- `test_a_link_signed_with_another_key_is_refused`
- `test_a_badly_formed_token_is_refused`
- `test_an_expired_link_is_refused`
- `test_the_first_click_records_the_decision`
- `test_a_second_click_changes_nothing`
- `test_a_claim_that_is_not_waiting_is_never_changed`

### Integration tests
1. Run `uv run pytest` to verify all earlier module tests still pass
2. Run `uv run approvals.py list` to see waiting claims with links
3. Run `uv run approvals.py decide "<approve_link>"` twice to test first-click-wins
4. Run `uv run check.py` to verify code quality

## What will not be done

- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (all given and locked)
- No changes to database schema or migration scripts
- No new web pages or routes
- No changes to the key storage mechanism in `data/approval.key`
- No logging or monitoring code (the calling code in `approvals.py` handles that)
- No validation of claim_id against the database (the calling code does that)
- No handling of key rotation or multiple keys

## Implementation order

1. **Import statements** - Add `hmac`, `hashlib`, and `re` at the top of `links.py`
2. **`sign()` function** - Simplest building block, needed by other functions
3. **`make_token()` function** - Uses `sign()`, straightforward string formatting
4. **`check_token()` function** - Most complex: format validation, signature verification, expiry check
5. **`record_decision()` function** - Database UPDATE with guarded WHERE clause
6. **Run tests** - Verify each function works correctly and integration succeeds

# Module 5: Execution Plan

## Files to Change

### `links.py` (modify)
Fill in the four functions with their implementations:

1. **`sign(payload: str, key: bytes) -> str`**
   - Import `hmac` and `hashlib` at the top of the file
   - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)` to create the HMAC
   - Return `.hexdigest()` to get 64 lowercase hex characters

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` to get the signature
   - Return `f"{payload}.{signature}"`

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Return `("invalid", "", "")` immediately for empty tokens
   - Split on `.` and validate exactly 4 parts
   - Validate form: claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is all digits, signature is 64 hex chars
   - Recompute the signature and use `hmac.compare_digest()` to compare
   - If signature doesn't match, return `("invalid", "", "")`
   - If `now >= int(expiry)`, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
   - Use parameters: `(new_status, "manager", claim_id, "manager_review")`
   - Get the cursor and check `cursor.rowcount`
   - Return `True` if `rowcount == 1` (first click), `False` otherwise

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module5.py` — must pass all 9 tests
2. **Full test suite:** `uv run pytest` — all earlier module tests must still pass
3. **Integration test:** `uv run approvals.py list` — verify a waiting claim shows Approve and Reject links
4. **Decision recording:** `uv run approvals.py decide "<approve link>"` — verify it prints "Decision recorded: approved"
5. **Idempotency:** Run the same decide command again — verify it prints "Decision already recorded"
6. **Code quality:** `uv run check.py` — must pass every line

## What We Will Not Do

- Not changing any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Not adding new tables or modifying the database schema
- Not adding logging, error handling, or input sanitization beyond what the tests require (that's `approvals.py`'s job)
- Not implementing web endpoints (they already exist in `approval_pages.py`)
- Not creating the secret key file (it's created automatically by `approvals.py` on first use)
- Not handling edge cases like null bytes in tokens or SQL injection (the functions receive clean inputs from `approvals.py`)

## Order of Implementation

1. Import `hmac` and `hashlib` at the top of `links.py`
2. Implement `sign()` — the foundation for signatures
3. Implement `make_token()` — uses `sign()`
4. Implement `check_token()` — the most complex, with form validation, signature check, and expiry check
5. Implement `record_decision()` — the database operation
6. Run all tests to verify

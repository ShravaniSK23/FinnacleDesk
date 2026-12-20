# Module 5: Code Generation Plan

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line from `sign()`
- [x] Create HMAC object: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return `.hexdigest()` to get the 64-character lowercase hex string

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line from `make_token()`
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`

## Step 4: Implement check_token() - form validation
- [x] Remove the `raise NotImplementedError` line from `check_token()`
- [x] Handle empty tokens: if `not token or not token.strip()`, return `("invalid", "", "")`
- [x] Split the token: `parts = token.split(".")`
- [x] Check for exactly 4 parts: if `len(parts) != 4`, return `("invalid", "", "")`
- [x] Unpack parts: `claim_id, decision, expiry_str, provided_sig = parts`

## Step 5: Implement check_token() - validate each part
- [x] Validate claim_id pattern: check if it matches `EXP-\d+` (starts with "EXP-", followed by digits)
- [x] Validate decision: check if it's exactly "approve" or "reject"
- [x] Validate expiry: check if `expiry_str` is all digits and not empty
- [x] Validate signature: check if `provided_sig` has exactly 64 characters and all are hex (0-9a-f)
- [x] If any validation fails, return `("invalid", "", "")`

## Step 6: Implement check_token() - signature verification
- [x] Build the payload to verify: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 7: Implement check_token() - expiry check
- [x] Convert expiry string to int: `expiry = int(expiry_str)`
- [x] Check if expired: if `now >= expiry`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 8: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line from `record_decision()`
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Check the row count: `return cursor.rowcount == 1`

## Step 9: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all earlier module tests still pass
- [x] Run `uv run check.py` and verify code quality checks pass
- [x] Run `uv run approvals.py list` to verify integration (may need to file RC-10 first)
- [x] Run `uv run approvals.py decide "<link>"` twice to verify first-click-wins behavior

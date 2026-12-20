# Module 5: Requirements

## Goal
Build four functions in `links.py` that create and validate signed approval links for the manager, ensuring links cannot be forged and that only the first decision is recorded even if the manager clicks twice.

## Functional Requirements

### FR1: Create signed tokens
`sign()` creates an HMAC-SHA256 signature of a payload using a secret key, returning 64 lowercase hexadecimal characters.

`make_token()` builds a token in the format `claim_id.decision.expires_at.signature` where the signature covers the first three parts.

**Test:** Unit tests verify that tokens have the correct format and that changing any character invalidates the signature.

### FR2: Validate token form and signature
`check_token()` validates that a token has exactly four dot-separated parts: a claim ID matching the pattern `EXP-\d+`, a decision of "approve" or "reject", an expiry as digits, and a 64-character hexadecimal signature.

The signature is checked using `hmac.compare_digest()` to prevent timing attacks (the time taken to compare doesn't reveal how many characters matched).

**Test:** Unit tests confirm that tokens with wrong form (bad claim ID pattern, wrong decision, non-hex signature) or forged signatures are rejected with status "invalid".

### FR3: Detect expired tokens
`check_token()` returns "expired" status if the current time is at or after the expiry timestamp. A valid signature is required; otherwise the token is "invalid" regardless of expiry.

**Test:** Unit tests verify that tokens at exactly the expiry time and tokens past expiry both return "expired", while tokens before expiry return "ok".

### FR4: Record decisions exactly once
`record_decision()` uses one guarded UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause ensures only waiting claims are changed.

The function checks `cursor.rowcount` after the UPDATE: a count of 1 means this was the first click (returns True); a count of 0 means the claim was already decided (returns False).

**Test:** Unit tests verify that the first call changes the status and returns True, the second call with a different decision returns False and changes nothing, and calls on non-waiting claims return False.

## Guardrails

**G1: Signatures cannot be forged.** HMAC-SHA256 is a cryptographic hash; without the secret key (stored in `data/approval.key`), an attacker cannot create a valid signature for a different claim ID or decision. Any altered token fails signature validation.

**How enforced:** `sign()` uses Python's `hmac` module with SHA-256. `check_token()` recomputes the signature and uses `hmac.compare_digest()` for constant-time comparison.

**G2: Only the first decision is recorded.** The UPDATE's WHERE clause includes `status = 'manager_review'`, so the UPDATE matches a row only if the claim is still waiting. Once decided, the status changes and the WHERE clause no longer matches.

**How enforced:** The database UPDATE is atomic. Two clicks at the same moment will execute sequentially (SQLite uses `BEGIN IMMEDIATE` for the transaction), and only the first finds `status = 'manager_review'`.

**G3: The secret key never leaves the system.** The key is never logged, printed, or committed to version control. `links.py` receives the key as a parameter; it doesn't read or store it.

**How enforced:** `approvals.py` loads the key and passes it to the functions. The key file `data/approval.key` is in `.gitignore`. No function in `links.py` writes to files or logs.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module5.py`** (locked, cannot be changed):
   - `test_the_signature_is_hmac_sha256_in_hex`: signature format and uniqueness
   - `test_a_good_link_works`: token creation and validation for valid tokens
   - `test_a_changed_letter_is_refused`: signature detects any alteration
   - `test_a_link_signed_with_another_key_is_refused`: key mismatch detection
   - `test_a_badly_formed_token_is_refused`: form validation
   - `test_an_expired_link_is_refused`: expiry boundary at exact moment
   - `test_the_first_click_records_the_decision`: first click updates database
   - `test_a_second_click_changes_nothing`: second click is ignored
   - `test_a_claim_that_is_not_waiting_is_never_changed`: status guard works

2. **Integration test with `approvals.py`**: Create a waiting claim, generate links with `uv run approvals.py list`, use `uv run approvals.py decide` to record a decision, and verify that the second identical command reports "already recorded".

3. **Full test suite**: `uv run pytest` runs all module tests including earlier modules.

4. **Code quality**: `uv run check.py` validates code style and quality.

# Module 5: Requirement Verification Questions

## Question 1: Token validation order
When checking a token, should we validate the signature before checking expiry, or check expiry first?

**Options:**
- A. Check signature first, then expiry (reject invalid tokens immediately regardless of time)
- B. Check expiry first, then signature (faster for expired tokens, but takes time on forged expired tokens)
- C. Check form and expiry first, then signature (most efficient)
- D. Check all three aspects simultaneously

**Recommended:** A — Check signature first, then expiry, because a forged token should always return "invalid" even if it's also expired. The tests show this: `test_an_expired_link_is_refused` expects "expired" status, meaning the signature was valid but time passed.

**Reasoning:** Security-first approach: reject bad signatures immediately, then check business rules like expiry.

[Answer]: A

---

## Question 2: Token form validation
What counts as "wrong form" for a token?

**Options:**
- A. Only check that it has exactly 4 parts separated by dots
- B. Check 4 parts, claim ID pattern (EXP-\d+), decision (approve|reject), expiry (digits), signature (64 hex)
- C. Check 4 parts and that signature is 64 characters
- D. Let the signature check catch form errors

**Recommended:** B — Check all aspects of form, because the tests and docstring specify: "claim IDs look like EXP-0035, the decision is approve or reject, the expiry is digits, the signature is 64 hex characters"

**Reasoning:** The tests use tokens like "EXP-0035.pay.1800172800.{sig}" (wrong decision) and expect "invalid", so we must validate the decision field.

[Answer]: B

---

## Question 3: Exact expiry boundary
At the exact moment of expiry (now == expires_at), is the token expired or still valid?

**Options:**
- A. Still valid (now must be strictly greater than expires_at to be expired)
- B. Expired (now >= expires_at means expired)
- C. Ambiguous, either interpretation is acceptable
- D. Other (please describe)

**Recommended:** B — Expired at the exact moment, because the test `test_an_expired_link_is_refused` checks both `NOW - 1` and `NOW` and expects both to be "expired". The comment says "now is at or after the expiry".

**Reasoning:** The docstring says "expired (now is at or after the expiry)" and the test confirms this.

[Answer]: B

---

## Question 4: Empty or whitespace-only tokens
How should we handle empty strings or whitespace-only tokens?

**Options:**
- A. Return ("invalid", "", "") immediately without processing
- B. Try to parse them and let them fail form validation
- C. Strip whitespace first, then check if empty
- D. Other (please describe)

**Recommended:** A — Return invalid immediately, because empty tokens have no claim_id or decision to extract, and the tests show that `check_token("", KEY, NOW)` expects `("invalid", "", "")`.

**Reasoning:** Efficiency and clarity: an empty token cannot possibly be valid.

[Answer]: A

---

## Question 5: Database transaction behavior in record_decision
Since record_decision doesn't commit, should it check the row count immediately after the UPDATE to return True/False?

**Options:**
- A. Yes, check cursor.rowcount immediately after UPDATE to determine if this was the first click
- B. No, query the status afterward to see if it changed
- C. Both: check rowcount and verify the status as a safety measure
- D. Other (please describe)

**Recommended:** A — Use cursor.rowcount immediately after the UPDATE, because that's the standard way to check if an UPDATE with a WHERE clause matched any rows. The WHERE clause `status = 'manager_review'` ensures only the first click changes a row.

**Reasoning:** This is exactly what the docstring says: "The row count says whether it changed a row: 1 means this click was first; 0 means someone already decided."

[Answer]: A
 
---

## Question 6: Case sensitivity for decision values
Should "Approve" or "APPROVE" be accepted, or only lowercase "approve" and "reject"?

**Options:**
- A. Accept any case (approve, Approve, APPROVE) by converting to lowercase
- B. Only accept exact lowercase "approve" and "reject"
- C. Accept mixed case in input but always store lowercase
- D. Other (please describe)

**Recommended:** B — Only exact lowercase, because the tests use "approve" and "reject" and the token format in the docstring shows lowercase. The form validation should reject anything else.

**Reasoning:** Strict validation prevents errors. The tests expect "EXP-0035.pay.1800172800.{sig}" to be invalid because "pay" is not a valid decision.

[Answer]: B

---

## Assumptions

1. **The key is always 32 bytes:** The tests use `KEY = b"k" * 32` and `approvals.py` creates 32-byte keys with `secrets.token_bytes(32)`.

2. **Payload encoding for HMAC is UTF-8:** Standard practice for HMAC with string data, and Python's hmac module expects bytes.

3. **The signature must be lowercase hex:** The test checks `all(c in "0123456789abcdef" for c in sign("a", KEY))`, confirming lowercase.

4. **record_decision updates exactly two fields:** `status` to new_status and `decided_by` to 'manager', as shown in the WHERE clause requirement.

5. **No logging or error messages in links.py:** It's a pure logic module; `approvals.py` handles logging.

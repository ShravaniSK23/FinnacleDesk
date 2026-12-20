# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py`
Fill in `decide_claim(claim, rules, earlier_claims, today)`:
- Parse the expense_date string to a `datetime.date` object
- Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` for fast duplicate lookup
  - Normalize vendor by: strip whitespace, convert to uppercase, collapse multiple spaces to single spaces
- Check FIN-001 (meal limit):
  - Get the employee's grade from the claim
  - Look up the limit for that grade in `rules["meal_limit"]`
  - If grade not found or amount > limit: check fails
  - If amount <= limit: check passes
- Check FIN-003 (deadline):
  - Calculate age: `(today - expense_date).days`
  - If age <= `rules["max_age_days"]`: check passes
  - If age > max_age_days: check fails
- Check FIN-008 (duplicate):
  - Normalize the claim's vendor the same way
  - Look up `(normalized_vendor, expense_date)` in the set
  - If found: check fails
  - If not found: check passes
- Build the checks list with all three checks (rule_id, name, checked, passed)
- Determine decision and decided_by based on which checks passed/failed:
  - If FIN-008 failed: refused, FIN-008
  - Else if FIN-003 failed: refused, FIN-003
  - Else if all passed: approved, AUTO-001
  - Else (FIN-001 failed but not a refusal): manager_review, ""
- Return the result dict

## Tests

The existing test file `tests/test_module4.py` covers all scenarios with 11 tests. No new tests are needed.

## What This Plan Will NOT Do

This module will NOT implement:
- Validation of receipt data format (that's in receipt_reader.py)
- The desk's additional AUTO-001 guardrails (category check, instruction text detection, auto-approval limit) - those are already in claim_decision.py
- Multi-currency support or exchange rates
- Historical rule changes (versioning of the rule card)
- Batch processing of multiple claims

These features are either already implemented in the given files or are outside this module's scope.

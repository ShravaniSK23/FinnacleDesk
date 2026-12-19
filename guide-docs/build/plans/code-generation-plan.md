# Module 4: Code Generation Plan

## Step 1: Helper function to normalize vendor names
- [x] Define a helper function `_normalize_vendor(vendor: str) -> str` inside claim_rules.py
- [x] Strip leading and trailing whitespace
- [x] Convert to uppercase
- [x] Use regex or repeated replacement to collapse multiple consecutive spaces into single spaces
- [x] Return the normalized string

## Step 2: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create an empty set for earlier claim pairs
- [x] Iterate through `earlier_claims`
- [x] For each earlier claim, normalize its vendor and pair it with its expense_date
- [x] Add the tuple `(normalized_vendor, expense_date)` to the set
- [x] This set will be used for O(1) duplicate lookup

## Step 3: Parse and prepare claim data
- [x] Parse the claim's `expense_date` string to `datetime.date` using `date.fromisoformat(claim["expense_date"])`
- [x] Get the employee's grade from `claim["grade"]`
- [x] Get the claim amount from `claim["amount"]`
- [x] Normalize the claim's vendor using the helper function

## Step 4: Check FIN-001 (meal limit)
- [x] Look up the grade in `rules["meal_limit"]`
- [x] If the grade exists in the dict and amount <= limit: `fin001_passed = True`
- [x] Otherwise: `fin001_passed = False`
- [x] Build the check dict with:
  - `rule_id`: "FIN-001"
  - `name`: "Meal limit for grade"
  - `checked`: a string describing the comparison (e.g. "₹1200 against limit ₹2500 for grade 3")
  - `passed`: fin001_passed

## Step 5: Check FIN-003 (deadline)
- [x] Calculate the age: `age_days = (today - expense_date).days`
- [x] Get `max_age_days = rules["max_age_days"]`
- [x] If `age_days <= max_age_days`: `fin003_passed = True`
- [x] Otherwise: `fin003_passed = False`
- [x] Build the check dict with:
  - `rule_id`: "FIN-003"
  - `name`: "Within 30-day deadline"
  - `checked`: a string describing the comparison (e.g. "30 days old (within 30-day limit)")
  - `passed`: fin003_passed

## Step 6: Check FIN-008 (duplicate)
- [x] Create the tuple `(normalized_vendor, claim["expense_date"])` from the current claim
- [x] Check if this tuple exists in the earlier claims set
- [x] If found in set: `fin008_passed = False` (duplicate detected)
- [x] If not found: `fin008_passed = True`
- [x] Build the check dict with:
  - `rule_id`: "FIN-008"
  - `name`: "Not a duplicate"
  - `checked`: a string describing what was compared (e.g. "CAFE AROMA on 2026-12-07 against earlier claims")
  - `passed`: fin008_passed

## Step 7: Build the checks list
- [x] Create a list with the three check dicts in order: FIN-001, FIN-003, FIN-008
- [x] This list will be included in the return value

## Step 8: Determine decision and decided_by
- [x] Check the three flags in priority order:
  - If `not fin008_passed`: `decision = "refused"`, `decided_by = "FIN-008"`
  - Else if `not fin003_passed`: `decision = "refused"`, `decided_by = "FIN-003"`
  - Else if `fin001_passed`: `decision = "approved"`, `decided_by = "AUTO-001"`
  - Else: `decision = "manager_review"`, `decided_by = ""`

## Step 9: Return the result dict
- [x] Return a dict with three keys:
  - `"decision"`: the decision string
  - `"decided_by"`: the decided_by string
  - `"checks"`: the checks list

## Step 10: Test and verify
- [x] Run `uv run pytest tests/test_module4.py` to verify all tests pass
- [x] Verify the helper function correctly normalizes vendor names
- [x] Verify the duplicate set is built correctly
- [x] Verify dates are compared as date objects, not strings

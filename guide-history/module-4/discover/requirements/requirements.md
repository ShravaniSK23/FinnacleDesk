# Module 4: Requirements

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or send to manager review based on three Finance rules applied in code. The decision logic must be in plain Python (no AI, no files, no database) so it cannot be fooled by malicious text on a receipt.

## Functional Requirements

### FR1: FIN-001 Meal limit check by grade
The function checks if the claim amount is at or under the meal limit for the employee's grade from the rules dict. If the grade has a limit and the amount is at or under it, the check passes. If the amount is over the limit, or if the grade is unknown (empty string or not in the rules dict), the check fails.

**Test:** `test_exactly_at_the_meal_limit_passes` — amount 2500 for grade 3 (limit 2500) passes. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` — amount 2501 for grade 3 goes to manager_review.

### FR2: FIN-003 Deadline check (30 days)
The function calculates the age of the expense as `(today - expense_date).days` and checks if it is at most `max_age_days` (30 by default). The expense_date string (YYYY-MM-DD format) is parsed to `datetime.date` for comparison. If the age is 30 days or less, the check passes. If 31 days or more, the check fails and the claim is refused with decided_by "FIN-003".

**Test:** `test_thirty_days_old_passes` — expense_date "2026-11-09" on today "2026-12-09" (exactly 30 days) passes. `test_thirty_one_days_old_is_refused_by_fin_003` — expense_date "2026-11-08" (31 days old) is refused by FIN-003.

### FR3: FIN-008 Duplicate check
The function builds a set of (normalized_vendor, expense_date) pairs from `earlier_claims`, where normalized_vendor is the vendor name converted to uppercase with consecutive spaces collapsed to a single space (after stripping leading/trailing spaces). For the current claim, the vendor is normalized the same way, and the pair (normalized_vendor, expense_date) is looked up in the set. If found, the check fails and the claim is refused with decided_by "FIN-008". Otherwise it passes.

**Test:** `test_a_duplicate_is_refused_by_fin_008` — vendor "Cafe  Aroma " (with extra spaces) matches earlier claim with vendor "CAFE AROMA" and same date, refused by FIN-008. `test_same_vendor_on_another_day_is_not_a_duplicate` — same vendor with different date passes.

### FR4: Decision logic based on check results
The function returns a dict with `decision`, `decided_by`, and `checks`:
- If FIN-008 fails (duplicate found), return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
- Else if FIN-003 fails (past deadline), return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
- Else if FIN-001 passes (within limit), return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`
- Else (over limit or no known limit), return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`

**Test:** `test_a_duplicate_wins_over_the_deadline` — when both FIN-008 and FIN-003 fail, decided_by is "FIN-008" (duplicate has priority).

### FR5: Checks list with what was compared
Each check in the `checks` list has four fields: `rule_id` (e.g. "FIN-001"), `name` (human-readable rule name), `checked` (a string describing what was compared), and `passed` (True or False). The three checks (FIN-001, FIN-003, FIN-008) are always in the list, in that order, regardless of which one failed.

**Test:** `test_each_check_says_what_was_compared` — every check has a non-empty `checked` field and a boolean `passed` field.

## Guardrails (what must never happen, enforced in code)

### GR1: No I/O or AI calls inside decide_claim
The function must be pure: no AI calls, no file reads, no database queries, no clock access. Everything it needs (claim data, rules, earlier claims, today's date) arrives as arguments. This keeps the decision logic testable and impossible to fool with prompt injection.

**Enforcement:** The function signature has only four arguments (claim, rules, earlier_claims, today), and the implementation uses only those arguments and standard library functions (datetime.date.fromisoformat, string methods).

**Test:** All tests in `test_module4.py` run with no API key, no files, no database — they pass plain Python dicts and call the function directly.

### GR2: Anything not clearly fine goes to manager review, never to approval
If the meal limit check fails (over the limit, or no known limit for the grade), the decision must be "manager_review", not "approved". Only claims that pass all three checks can be approved automatically with AUTO-001.

**Enforcement:** The decision logic checks `if fin001_passed and fin003_passed and fin008_passed: return approved with AUTO-001`, otherwise returns manager_review (unless a refusal rule applies).

**Test:** `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` and `test_no_known_limit_for_the_grade_goes_to_the_manager` both confirm decision is "manager_review", not "approved".

## How Requirements Are Tested

1. **Meal limit check:** `pytest tests/test_module4.py::test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`
2. **Deadline check:** `pytest tests/test_module4.py::test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`
3. **Duplicate check:** `pytest tests/test_module4.py::test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`
4. **Decision logic:** `pytest tests/test_module4.py::test_a_claim_that_passes_all_three_rules_is_approved`
5. **Checks structure:** `pytest tests/test_module4.py::test_each_check_says_what_was_compared`
6. **Full flow:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)"
7. **All tests:** `uv run pytest` and `uv run check.py`

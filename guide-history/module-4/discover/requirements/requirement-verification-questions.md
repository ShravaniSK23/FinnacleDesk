# Module 4: Requirements Verification Questions

Please answer each question. Leave your answer on the `[Answer]:` line.

---

## Q1: Duplicate detection - vendor normalization

When checking if a vendor matches an earlier claim's vendor, how should spaces and capitals be handled?

A. Exact match only (spaces and capitals must match exactly)  
B. Normalize by converting to uppercase and collapsing multiple spaces to single spaces  
C. Remove all spaces and convert to uppercase  
D. Other (please describe)

**Recommended: B** — The docstring says "ignoring capitals and extra spaces" and gives the example "Cafe  Aroma" matching "CAFE AROMA". This means normalize to uppercase and collapse multiple consecutive spaces to single spaces.

[Answer]: B

---

## Q2: Date comparison for the deadline

The deadline rule (FIN-003) says "at most max_age_days old passes (30 days passes, 31 fails)". How should we calculate the age?

A. `(today - expense_date).days <= max_age_days`  
B. `(today - expense_date).days < max_age_days`  
C. Parse dates as text and compare strings  
D. Other (please describe)

**Recommended: A** — The test shows expense_date "2026-11-09" on today "2026-12-09" (exactly 30 days) passes, while "2026-11-08" (31 days) fails. The rule is "at most", which means less than or equal to (<=).

[Answer]: A

---

## Q3: When a claim fails multiple rules

If a claim is both a duplicate AND past the deadline, which decided_by should be returned?

A. "FIN-008" (duplicate wins)  
B. "FIN-003" (deadline wins)  
C. Both (comma-separated)  
D. Other (please describe)

**Recommended: A** — The test `test_a_duplicate_wins_over_the_deadline` shows that when both fail, decided_by is "FIN-008". The docstring says check in order and "refused with decided_by FIN-008 if a duplicate, else FIN-003 if past the deadline", which means FIN-008 has priority.

[Answer]: A

---

## Q4: Over the meal limit - decision

A claim that's one rupee over the meal limit for the employee's grade should be:

A. Approved (close enough)  
B. Refused  
C. Sent to manager_review  
D. Other (please describe)

**Recommended: C** — The test `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` checks that decision is "manager_review" with decided_by "". The docstring says "anything not clearly fine goes to a person, never to approval."

[Answer]: C

---

## Q5: Unknown grade - decision

If the employee's grade is "" (empty string, meaning unknown), what should decide_claim return?

A. Approved (assume lowest limit)  
B. Refused  
C. Sent to manager_review  
D. Other (please describe)

**Recommended: C** — The test `test_no_known_limit_for_the_grade_goes_to_the_manager` shows decision is "manager_review". Without a known limit, we can't auto-approve.

[Answer]: C

---

## Q6: Check structure

Each check in the "checks" list should have which fields?

A. rule_id, passed  
B. rule_id, name, checked, passed  
C. rule_id, name, reason, passed  
D. Other (please describe)

**Recommended: B** — The docstring says: "Each check is {\"rule_id\": ..., \"name\": ..., \"checked\": \"<what was compared>\", \"passed\": True/False}". The test `test_each_check_says_what_was_compared` verifies that check["checked"] exists and check["passed"] is a bool.

[Answer]: B

---

## Assumptions

1. The expense_date in the claim dict is a string in "YYYY-MM-DD" format and needs to be parsed to datetime.date for comparison.
2. The vendor string in both the claim and earlier_claims may have leading/trailing spaces that should be stripped before normalization.
3. The three checks (FIN-001, FIN-003, FIN-008) should always be in the checks list, in that order, regardless of which one failed.
4. The amount in the claim dict is already a number (float or int), not a string.
5. The duplicate check should be case-insensitive and space-insensitive for the vendor name, but date must match exactly.
6. When all three rules pass, the decision is "approved" with decided_by "AUTO-001" (not "FIN-001" or any other rule).

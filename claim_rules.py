"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name: strip, uppercase, collapse multiple spaces to single spaces."""
    # Strip leading/trailing whitespace and convert to uppercase
    normalized = vendor.strip().upper()
    # Collapse multiple consecutive spaces into single spaces
    normalized = re.sub(r'\s+', ' ', normalized)
    return normalized


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Build the duplicate detection set from earlier claims
    earlier_set = set()
    for earlier in earlier_claims:
        normalized = _normalize_vendor(earlier["vendor"])
        earlier_set.add((normalized, earlier["expense_date"]))
    
    # Parse and prepare claim data
    expense_date = date.fromisoformat(claim["expense_date"])
    grade = claim["grade"]
    amount = claim["amount"]
    normalized_vendor = _normalize_vendor(claim["vendor"])
    
    # Check FIN-001: Meal limit for grade
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade)
    if limit is not None and amount <= limit:
        fin001_passed = True
        fin001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    elif limit is not None:
        fin001_passed = False
        fin001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"grade {grade or '(unknown)'}: no limit found"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Check FIN-003: Deadline (30 days)
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    
    if fin003_passed:
        fin003_checked = f"{age_days} days old (within {max_age_days}-day limit)"
    else:
        fin003_checked = f"{age_days} days old (exceeds {max_age_days}-day limit)"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Within 30-day deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Check FIN-008: Duplicate
    claim_pair = (normalized_vendor, claim["expense_date"])
    fin008_passed = claim_pair not in earlier_set
    
    if fin008_passed:
        fin008_checked = f"{normalized_vendor} on {claim['expense_date']}: not in earlier claims"
    else:
        fin008_checked = f"{normalized_vendor} on {claim['expense_date']}: duplicate found"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Build the checks list
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Determine decision and decided_by
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        decision = "manager_review"
        decided_by = ""
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }

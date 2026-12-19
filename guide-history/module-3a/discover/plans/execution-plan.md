# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Import `csv` and `Path` from pathlib at the top
- Create an empty Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero inputs)
- Add the `@mcp.tool()` decorated function `get_my_expense_claims`
- Read `asker_id` from `ctx.request_context.meta` using `getattr()`
- Raise `ValueError` if `asker_id` is `None`
- Load `data/expense_claims.csv` using relative path
- Filter claims where `employee_id == asker_id`
- Sort by `submitted_on` descending (newest first)
- Format amount with rupee symbol (₹)
- Return as JSON string with all 8 CSV fields per claim
- Log to stderr: "get_my_expense_claims called by {asker_id}"

**Lines affected:** Approximately 40-50 new lines after line 44 (after the search_handbook function).

## Tests to Run

### 1. Module 3a Tests
**Command:** `uv run pytest tests/test_module3a.py`

**Expected:** All 7 tests pass:
- `test_the_tool_exists`
- `test_an_employee_sees_only_their_own_claims`
- `test_claims_come_newest_first`
- `test_each_claim_has_the_described_fields`
- `test_the_tool_takes_no_inputs`
- `test_a_call_with_no_asker_is_refused`
- `test_an_unknown_employee_gets_no_claims`

### 2. Manual Tool Check - Single Claim Employee
**Command:** `uv run tools_check.py --as E017`

**Expected:** Returns 1 claim (EXP-0033) with all fields, amount formatted with ₹

### 3. Manual Tool Check - Multiple Claims Employee
**Command:** `uv run tools_check.py --as E012`

**Expected:** Returns 2 claims (EXP-0031, EXP-0027) in that order

### 4. Full System Check
**Command:** `uv run check.py`

**Expected:** All existing checks pass (the chat page won't use this tool yet, but the system should remain stable)

## What Will Not Be Done

1. **No agent logic:** Part 3b will build the agent that decides when to call this tool
2. **No changes to handler.py or main.py:** The chat page doesn't call this tool yet
3. **No new test file:** The locked tests in `test_module3a.py` are sufficient
4. **No changes to mcp_runtime.py or given files:** They already work correctly
5. **No employee data loading:** We don't need to validate employee IDs against `employees.csv`; unknown employees simply get empty results

## Work Units

This is one unit of work:
1. Add the tool function and its supporting Pydantic model to `server.py`
2. Run all four test commands to verify correctness

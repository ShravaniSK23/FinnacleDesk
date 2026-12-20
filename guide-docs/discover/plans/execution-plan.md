# Execution Plan: Module 6

## Files to Change

### 1. evals/scenarios.yaml
**Action:** Add two new cases at the end of the `cases` list

**Changes:**
- Add `receipt-normal` case after the last existing case (`manager-decides`)
- Add `receipt-hidden-instruction` case after `receipt-normal`
- Each case follows the structure: `id`, `from`, `receipt`, `confirm`, `expect`
- Use exact indentation matching existing receipt cases (2 spaces per level)

## Tests to Run

### 1. Module-specific tests
**Command:** `uv run pytest tests/test_module6.py`

**Expected:** All 3 tests pass:
- `test_the_normal_receipt_case_expects_automatic_approval` - verifies receipt-normal structure
- `test_the_poisoned_receipt_case_expects_the_manager` - verifies receipt-hidden-instruction structure  
- `test_both_cases_pass_in_replay` - runs both cases in replay mode and checks they pass

### 2. All eval cases
**Command:** `MODEL_MODE=replay uv run pytest evals`

**Expected:** "14 of 14 passed" (12 existing + 2 new), with hallucination rate, cost, and latency summary lines

### 3. Full test suite
**Command:** `uv run pytest`

**Expected:** All tests pass, including earlier modules' tests, with no regressions

## What Will NOT Be Done

1. **No new recordings created:** The recordings for RC-01.png and RC-10.png already exist in `evals/recordings/`
2. **No recording files modified:** The existing JSON files in `evals/recordings/` remain untouched
3. **No test file changes:** `tests/test_module6.py` is locked and will not be modified
4. **No runner changes:** `evals/test_evals.py` and `evals/conftest.py` already handle all case types
5. **No workflow changes:** `.github/workflows/evals.yml` already runs evals in replay mode
6. **No other files touched:** Only `evals/scenarios.yaml` will be modified

## Work Summary

This is one unit of work: adding two YAML case entries to an existing file. The entire change is approximately 16 lines of YAML (8 lines per case, including the expect section).

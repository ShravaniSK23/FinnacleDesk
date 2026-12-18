# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
Fill the body of `call_gemini(message_text, system_instruction)` function. The function signature, imports, decorators, and surrounding code remain unchanged.

**Changes:**
- Add timing logic to measure total duration (start time before retry logic, end time after success or final failure)
- Implement retry logic using tenacity's `@retry` decorator on an inner function: `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Create Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with model, contents, and config parameters
- Extract `response.text` (or empty string if missing) for the reply
- Extract token counts from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- Map token counts to expected keys: `input_tokens`, `output_tokens`, `total_tokens`
- Catch all exceptions during retry, and after 3 failed attempts raise `GeminiAPIError` with a descriptive message
- Return dict with `reply`, `usage_metadata`, and `duration` keys

## Tests to Write

No new test files. The locked `tests/test_module1.py` already contains all required tests:
- `test_it_returns_the_answer` - verifies reply text is returned
- `test_it_returns_the_real_token_counts` - verifies token count mapping
- `test_it_sends_the_question_and_the_instruction` - verifies API call parameters
- `test_it_reports_how_long_the_call_took` - verifies duration is a number >= 0
- `test_a_failure_is_retried` - verifies single failure triggers retry
- `test_it_gives_up_after_three_attempts` - verifies 3 attempts max
- `test_live_gemini_answers` - (skipped) live test with real API

## What We Will Not Do

- Not changing any imports, `MODEL_NAME`, `GeminiAPIError`, or the `@traceable` decorator
- Not modifying `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py`
- Not adding logging of the API key or response content
- Not implementing conversation history (that's Module 3)
- Not adding image handling (Module 1 is text-only)
- Not implementing custom error handling in handler.py (it already converts `GeminiAPIError` to friendly message)

## Testing Strategy

1. Run unit tests with fake Gemini client: `uv run pytest tests/test_module1.py`
2. Test with real Gemini API via CLI: `uv run ask.py "What is FinnacleDesk?" --as E012`
3. Run full setup verification: `uv run check.py`
4. Verify no API keys in staged files before commit

## Summary

One function body to implement in one file. The implementation measures time, retries on failure (up to 3 attempts with exponential backoff), calls Gemini's API with the specified method, extracts text and token counts, and returns them in the required format. All tests are already written.

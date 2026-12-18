# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send a question to Google's Gemini AI, return the answer with accurate token counts for cost tracking, and retry automatically when the service is temporarily unavailable.

## Functional Requirements

### FR1: Send question to Gemini and return answer
The function accepts a message string and a system instruction string, sends them to Gemini using the specified API method, and returns the AI's text response in a dictionary with key `"reply"`.

**Test method:** Call `call_gemini("What is my meal limit?", "Be brief.")` and verify the returned dict contains `reply` key with Gemini's text answer.

### FR2: Return accurate token counts
The function reads token counts from the response's `usage_metadata` field (specifically `prompt_token_count`, `candidates_token_count`, `total_token_count`) and returns them in the dict under `usage_metadata` key with the mapping: `{"input_tokens": prompt_token_count, "output_tokens": candidates_token_count, "total_tokens": total_token_count}`. Never estimate, invent, or substitute these values.

**Test method:** Verify the returned dict contains `usage_metadata` with all three count fields matching the values from Gemini's response object.

### FR3: Return call duration
The function measures the total time taken (in seconds) from start to finish, including all retry attempts and wait periods, and returns it in the dict under key `"duration"`.

**Test method:** Verify the returned dict contains `duration` as a number >= 0.

### FR4: Retry on failure, up to 3 attempts total
If the Gemini call raises any exception, the function retries. It makes at most 3 attempts in total, waiting 1 second before the second attempt and 2 seconds before the third attempt (exponential backoff: `wait_exponential(multiplier=1, min=1, max=4)`). If all 3 attempts fail, the function raises `GeminiAPIError` with a short error message.

**Test method:** Simulate failures and verify (a) a single failure triggers one retry, and (b) three consecutive failures result in exactly 3 attempts total before raising `GeminiAPIError`.

### FR5: Use specified API method
The function calls Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create the client, then `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))` to generate the response.

**Test method:** Inspect the actual call made to verify the model name, message content, and system instruction are passed correctly.

## Guardrails

### G1: API key security
The API key is read from the environment variable `GEMINI_API_KEY` (loaded from `.env` via `load_dotenv()`). The key must never be printed to console, written to any file, or logged. The given `load_dotenv()` call and `os.getenv()` usage ensure this.

**Enforcement:** Code review confirms no print, write, or log statement outputs the key. The final check command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds no key patterns in staged files.

### G2: Preserve existing code structure
The imports, `MODEL_NAME`, `GeminiAPIError` class, and `@traceable` decorator line above `call_gemini()` are given and must not be changed. Only the function body is modified. The locked test file `tests/test_module1.py` and other given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) remain unchanged.

**Enforcement:** Manual review of changes confirms only `call_gemini()` function body is modified in `gemini_client.py`.

### G3: Accurate cost tracking for LangSmith
The `@traceable` decorator sends call metadata to LangSmith, which calculates cost from the token counts. The token counts returned by `call_gemini()` must come directly from Gemini's `usage_metadata`, never estimated or invented, so LangSmith reports accurate costs.

**Enforcement:** Code inspection confirms token counts are read from `response.usage_metadata` fields with no arithmetic or estimation logic.

## Success Criteria
1. `uv run pytest tests/test_module1.py` passes all tests (live test skipped without RUN_LIVE=1).
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a reply and usage showing real token counts > 0.
3. `uv run check.py` passes all 7 checks.

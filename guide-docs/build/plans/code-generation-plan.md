# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Set up timing and retry structure
- [x] Record start time using `time.time()` at the beginning of `call_gemini()`
- [x] Define an inner function `_make_call()` that will contain the actual Gemini API call logic
- [x] Apply tenacity's `@retry` decorator to `_make_call()` with parameters: `stop=stop_after_attempt(3)`, `wait=wait_exponential(multiplier=1, min=1, max=4)`, `reraise=True`

**Why inner function?** We need to measure the total time including retries, so timing wraps around the retry logic. The `@retry` decorator goes on the inner function that makes the actual call.

### Step 2: Implement the Gemini API call
- [x] Inside `_make_call()`, create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why this structure?** The requirements specify this exact API call pattern. Creating the client inside the retry function means each retry gets a fresh client instance.

### Step 3: Execute the call with retry and handle failures
- [x] Wrap the `_make_call()` invocation in a try-except block
- [x] In the try block, call `response = _make_call()`
- [x] In the except block (catching all exceptions), raise `GeminiAPIError` with a message like "Gemini API failed after 3 attempts"

**Why catch all exceptions?** The requirements say "any exception" should trigger a retry. After 3 attempts, tenacity re-raises the last exception, which we catch and convert to `GeminiAPIError`.

### Step 4: Extract response text
- [x] Get the reply text using `getattr(response, "text", "")` to safely handle missing text attribute
- [x] This returns empty string if no text, as required

**Why getattr with default?** Gemini might return a response without text in some edge cases. Using `getattr` with empty string default matches the requirement "empty string if there is none".

### Step 5: Extract token counts from usage_metadata
- [x] Access `response.usage_metadata`
- [x] Read `prompt_token_count`, `candidates_token_count`, `total_token_count` attributes
- [x] Build the usage_metadata dict with the required key mapping: `{"input_tokens": usage_metadata.prompt_token_count, "output_tokens": usage_metadata.candidates_token_count, "total_tokens": usage_metadata.total_token_count}`

**Why this mapping?** The tests and LangSmith expect specific key names. We read the values directly from Gemini's response without estimation or calculation.

### Step 6: Calculate duration and return result
- [x] Record end time using `time.time()`
- [x] Calculate duration: `end_time - start_time`
- [x] Return dict with three keys: `{"reply": reply_text, "usage_metadata": usage_dict, "duration": duration}`

**Why measure at this level?** Duration includes all retry attempts and waits, giving the user the actual time they waited.

## Verification After Implementation

After writing the code, verify each requirement:
1. Run `uv run pytest tests/test_module1.py` - should pass 6 tests (live test skipped)
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` - should print reply with token counts
3. Run `uv run check.py` - all 7 checks should pass

# Requirements Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini call fails (network issue, rate limit, server error), which exceptions should trigger a retry?

**Options:**
- A. All exceptions (any error gets retried)
- B. Only specific Gemini API exceptions (need to know which ones)
- C. Any RuntimeError or similar generic exceptions
- D. Other (please describe)

**Recommended:** A - All exceptions. The tests use generic RuntimeError for failures, and production errors (network, rate limits) vary. Retrying any exception makes the desk more reliable.

[Answer]: A - Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.

---

## Question 2: Response text extraction
If Gemini returns an empty response or no text, what should `call_gemini()` return?

**Options:**
- A. Return an empty string "" for the reply field
- B. Raise GeminiAPIError 
- C. Return None for the reply field
- D. Other (please describe)

**Recommended:** A - Return empty string "". The docstring says `"reply": the answer's text ("" if there is none)`. Handler.py will display whatever we return.

[Answer]: A - Return an empty string "" for the reply field

---

## Question 3: Timing measurement
Should the duration field include the time spent in retries, or only the final successful call?

**Options:**
- A. Total time including all retry attempts
- B. Only the final successful call's duration
- C. Average time across all attempts
- D. Other (please describe)

**Recommended:** A - Total time including retries. The user cares about how long they waited, not just the last attempt. This matches real-world experience.

[Answer]: A - Measure total duration, including retries and waiting periods.

---

## Question 4: Token count reliability
If `usage_metadata` is missing from the response, what should we do?

**Options:**
- A. Return zeros for all token counts
- B. Raise GeminiAPIError 
- C. Use estimated counts based on text length
- D. Other (please describe)

**Recommended:** A - Return zeros. The requirement says "never estimate or invent them". If Gemini doesn't provide counts, zeros indicate "no data" rather than inventing numbers.

[Answer]: D — Read token counts directly from usage_metadata, using the specified field mappings. Do not estimate, invent, or substitute values.

---

## Assumptions

1. **Tenacity decorator placement:** The `@retry` decorator from tenacity will wrap the actual API call logic inside `call_gemini()`, not the entire function (since we need to track total duration across retries).

2. **API key validation:** We assume `.env` contains a valid `GEMINI_API_KEY`. The function doesn't validate the key format - if it's missing or invalid, Gemini will fail and we'll retry then raise GeminiAPIError.

3. **Model name:** We use the given `MODEL_NAME = "gemini-3.5-flash-lite"` without change.

4. **No logging of sensitive data:** While we log call attempts for debugging, we never log the API key or the full response content (which might contain user data).

5. **Single-turn only:** Module 1 handles one message at a time. The `message_text` and `system_instruction` are both strings. Multi-turn conversation history comes in a later module.

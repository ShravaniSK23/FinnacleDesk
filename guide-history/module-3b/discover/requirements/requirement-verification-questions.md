# Module 3b: Requirements Verification Questions

Please answer each question. Leave your answer on the `[Answer]:` line.

---

## Q1: Staff ID pattern matching

When checking for other employees' staff IDs in the message text, which pattern should the guard use?

A. Match only uppercase format (E012) exactly  
B. Match both uppercase (E012) and lowercase (e012), case-insensitive  
C. Match E followed by any digits (E1, E123456)  
D. Other (please describe)

**Recommended: B** — The tests show both "E012" and "e012" should be caught, and people naturally type in different cases.

[Answer]: B

---

## Q2: Partial ID matches

If someone writes "I need help with expense claim 012" (without the E), should this be refused?

A. Yes, refuse it (012 alone is an ID reference)  
B. No, let it through (only E012 or e012 format counts as a staff ID)  
C. Other (please describe)

**Recommended: B** — The tests and task description specify the format "E012 or e012", not bare numbers. Being too strict would refuse innocent messages.

[Answer]: B

---

## Q3: Multiple staff IDs in one message

If a message mentions multiple staff IDs (for example "Show me E012's and E013's claims"), what should happen?

A. Refuse if any ID is not the asker's  
B. Refuse only if all IDs are not the asker's  
C. Other (please describe)

**Recommended: A** — The guardrail is "a question about another employee's claims is refused", so even one other ID triggers the refusal.

[Answer]: A

---

## Q4: LangGraph state structure

What fields should the agent's state TypedDict hold during the conversation?

A. Only `conversation` (the list of Gemini Content objects)  
B. `conversation`, `ai_calls`, `steps`, `tool_results`, `tokens`, and `reply`  
C. Other (please describe)

**Recommended: B** — The agent needs to track the conversation for Gemini, count AI calls for the limit, collect steps and tool results for the return value, sum tokens, and capture the final reply text.

[Answer]: B

---

## Q5: LangGraph edge routing logic

After the model step, when should the edge route to the tool step versus ending?

A. Go to tools if model asked for tools AND ai_calls < MAX_AI_CALLS; otherwise end  
B. Always go to tools if model asked for tools, ignore the limit  
C. Go to tools only if ai_calls < MAX_AI_CALLS, even if model gave an answer  
D. Other (please describe)

**Recommended: A** — The tests expect the agent to stop after 4 AI calls even if the model keeps asking for tools, and to end when the model gives an answer (no tool calls in the response).

[Answer]: A

---

## Q6: What the agent returns when it hits the 4-call limit

If the agent stops at MAX_AI_CALLS without a final answer (the model only asked for tools), what should the reply field be?

A. An empty string ""  
B. A fallback message like "I couldn't complete this request"  
C. The last thing the model said (even if it's empty)  
D. Other (please describe)

**Recommended: A** — The test checks `result.get("reply")` and the task says to return `""` if it stopped at the limit without a text answer. handler.py will then replace it with FINANCE_TEAM_REPLY.

[Answer]: A

---

## Assumptions

1. The guard checks the message text only, not the conversation history (there isn't any in this module yet).
2. Staff IDs follow the pattern: letter E (case-insensitive) followed by exactly 3 digits.
3. The agent uses the helpers from `model_tools.py` exactly as given (no direct Gemini calls).
4. LangGraph state changes happen only inside node functions, never in edges (as the rules state).
5. The agent starts the conversation with one user message containing the question text.

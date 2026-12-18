# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. **Walk me through your architecture. Why this many parts?**
   The chat page sends messages to `main.py`'s FastAPI server, which calls `handle()` in `handler.py`. The handler calls `call_gemini()` in `gemini_client.py` to ask Gemini, then returns the reply with token counts and timing to display. This separation keeps the UI, routing, business logic, and AI integration each in their own file, making each piece testable independently.

2. **How do you know the AI's answer is right?**
   (Module 2 will cover handbook search and rule verification)

3. **What is the agent not allowed to do, and how is that enforced?**
   (Modules 3a, 3b, 4, 5 will cover guardrails and tool restrictions)

4. **What happens when the model's API fails or limits you?**
   In `gemini_client.py`, the `_make_call()` inner function has a `@retry` decorator that tries up to 3 times with exponential backoff (waiting 1 second, then 2 seconds). If all 3 attempts fail, it raises `GeminiAPIError`, which `handler.py` catches and converts to "I'm having trouble connecting right now. Please try again in a moment." In my test, a successful call took 2.7 seconds with 89 tokens.

5. **What data goes to the model, and should it?**
   The API key is read from `.env` using `os.getenv("GEMINI_API_KEY")` and never logged or printed. Each message includes only the user's question text and a system instruction defining FinnacleDesk's role. The employee ID and name come from the server's routing (via `--as E012` in CLI or the UI selection), never from the message text, so users can't impersonate others.

6. **Which data structure or algorithm does your system rely on, and why?**
   The retry mechanism in `gemini_client.py` uses exponential backoff with `wait_exponential(multiplier=1, min=1, max=4)`, which doubles the wait time between attempts (1s, 2s, up to 4s max). This gives Gemini's servers time to recover from temporary overload without hammering them with immediate retries. The `@retry` decorator and inner function structure ensure we measure the total duration including all waits, giving users accurate timing.

7. **What does one answer cost, and how slow is it?**
   My test question "What is FinnacleDesk?" used 44 input tokens and 45 output tokens (89 total) and took 2.7 seconds. The `@traceable` decorator on `call_gemini()` sends these counts to LangSmith, which calculates the cost per call. The token counts come directly from `response.usage_metadata.prompt_token_count` and `candidates_token_count`, never estimated, so LangSmith's cost tracking is accurate.

8. **What did you build, and how did you work?**
   I built the `call_gemini()` function body in `gemini_client.py` following the G.U.I.D.E. classroom workflow. The workflow had me write requirement verification questions first (which caught the token-count-on-failure decision early), then requirements, execution plan, and code generation plan before touching any code. Each stage stopped for approval, and I checked every deliverable against `checklists/module-1.md` before proceeding. The final commit `9639d8b` has the implementation plus the full audit trail in `guide-docs/audit.md` with timestamps from `date -u` at each stage.

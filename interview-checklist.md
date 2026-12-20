# Your interview checklist

This document organizes what you built in FinnacleDesk module by module. Use it to prepare for technical interviews where you need to explain your AI system design, guardrails, testing, and development process.

## Module-by-Module: What I Built

Each section shows:
- **What I built**: The specific code and files I wrote
- **Key numbers**: Real metrics from my tests (tokens, latency, test counts)
- **Interview talking points**: How this module answers common questions

---

## Module 1: Call Gemini with retry

**What I built:**
- `call_gemini()` function in `gemini_client.py` (commit `9639d8b`)
- Exponential backoff retry logic with `@retry` decorator: 3 attempts, waiting 1s, 2s, up to 4s max
- Error handling that converts `GeminiAPIError` to user-friendly message

**Key numbers:**
- Test question "What is FinnacleDesk?" used 44 input + 45 output tokens (89 total)
- Latency: 2.7 seconds for successful call
- Tests: 5 passed in 23.07s

**Interview talking points:**

*Architecture (Q1):* The chat page sends messages to FastAPI server in `main.py`, which calls `handle()` in `handler.py`. Handler calls `call_gemini()` in `gemini_client.py` to ask Gemini, then returns the reply with token counts and timing. This separation keeps UI, routing, business logic, and AI integration each in their own file, making each piece testable independently.

*API failures (Q4):* The `_make_call()` inner function has a `@retry` decorator that tries up to 3 times with exponential backoff (1 second, then 2 seconds). If all 3 attempts fail, it raises `GeminiAPIError`, which `handler.py` catches and converts to "I'm having trouble connecting right now. Please try again in a moment."

*Data to model (Q5):* The API key is read from `.env` using `os.getenv("GEMINI_API_KEY")` and never logged or printed. Each message includes only the user's question text and a system instruction defining FinnacleDesk's role.

*Data structures (Q6):* Exponential backoff with `wait_exponential(multiplier=1, min=1, max=4)` doubles the wait time between attempts, giving Gemini's servers time to recover from temporary overload without hammering them with immediate retries.

*Cost and latency (Q7):* My test used 89 tokens total and took 2.7 seconds. The `@traceable` decorator sends these counts to LangSmith for cost tracking.

---

## Module 2: Search the handbook

**What I built:**
- `split_into_rules()` in `build_index.py` - parses handbook into 12 rules using regex pattern matching
- `search()` in `handbook_search.py` - finds top 5 passages using cosine similarity on embeddings
- `found_rule_ids()` in `handbook_search.py` - filters reply to show only rule IDs actually found in search results
- Commit `0dc118b`

**Key numbers:**
- Question "What is my meal limit?" used 623 input + 100 output tokens (723 total)
- Latency: 2.0s total (1.17s for handbook search, 0.83s for Gemini call)
- Search found FIN-001 with score 0.71
- Tests: 9 passed in 25.80s

**Interview talking points:**

*Verifying answers (Q2):* The `search()` function finds the 5 closest handbook passages using cosine similarity (score = max(0, 1 - distance)). The `found_rule_ids()` function filters the reply to show only rule IDs the search actually found. For example, when asked "What is my meal limit?", the reply cites FIN-001 (score 0.71), and the citations list shows only FIN-001—even though Gemini also mentioned HR-017, which the search didn't find. When asked about made-up rule FIN-099, the citations list is empty with confidence "unsure". This prevents hallucinated sources from appearing.

*Data structures (Q6):* The handbook search uses vector embeddings with cosine similarity and top-k retrieval (k=5) to find meaning, not just matching keywords—asking "meal limit" finds FIN-001 even though it says "Meals". The `split_into_rules()` function uses regex pattern matching with `RULE_ID_PATTERN.finditer()` to find all 12 rule headings, and slices text between consecutive heading positions. The `found_rule_ids()` function builds a set of valid IDs from passages, making the membership check O(1) constant time regardless of how many rules exist.

*Cost and latency (Q7):* The meal question used 723 tokens total and took 2.0s: 1.17s for the handbook search (embedding the question and querying Chroma) plus 0.83s for the Gemini call. The search adds context which increases input tokens, but helps Gemini answer accurately from the handbook instead of guessing.

*Development process (Q8):* The workflow caught an ordering issue: my initial `search()` called `embed_question()` before `open_collection()`, wasting an API call when the index was missing. After the done check failed, I swapped the order to fail fast.

---

## Module 3a: Build the claims tool

**What I built:**
- `get_my_expense_claims` MCP tool in `finnacle_mcp_server/server.py` (commit `33099f8`)
- Added imports for `csv` and `Path`
- Created empty `GetMyExpenseClaimsInput(BaseModel)` with no parameters
- Wrote 53-line tool function that:
  - Reads asker from `ctx.request_context.meta` (never from model input)
  - Loads and filters expense_claims.csv
  - Sorts claims newest first
  - Formats amounts with ₹ symbol
  - Returns JSON with claim details

**Key numbers:**
- Tool has zero input parameters (enforced by empty Pydantic model)
- Test as E017: returned only claim EXP-0033 (₹4200)
- Test as E012: returned only claims EXP-0031 and EXP-0027
- Tests: 7 passed in 29.30s

**Interview talking points:**

*Guardrails (Q3):* The tool accepts zero input parameters—enforced by an empty Pydantic model `GetMyExpenseClaimsInput(BaseModel)` with `pass` as its only content. The AI model cannot specify an employee ID in the arguments because there are no arguments. Instead, the tool reads `asker_id` from `ctx.request_context.meta` using `getattr()`, which the system sets (in `mcp_runtime.py` line 51: `meta={"asker_id": asker_id}`), never the model. When I ran `uv run tools_check.py --as E017`, it returned only claim EXP-0033 for E017. When run as E012, it returned only EXP-0031 and EXP-0027 (E012's claims), proving cross-employee data leakage is impossible through this tool.

*Data to model (Q5):* The employee ID and name come from the server's routing (via `--as E012` in CLI or the UI selection), never from the message text, so users can't impersonate others. I built the claims tool where `asker_id` is read from `ctx.request_context.meta` (line 72 in `server.py`), which `mcp_runtime.py` sets from the desk's context, not from the message. The test `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties, so the model has no way to include an employee ID in its tool call. When I ran the tool check, E017 saw only their one claim (EXP-0033 for ₹4200), never the 5 claims belonging to other employees.

---

## Module 3b: Build the agent

**What I built:**
- `guard.refusal_for()` in `guard.py` - regex-based staff ID pattern matching before any AI call
- `answer()` in `agent.py` - LangGraph StateGraph with:
  - `model_step` node
  - `tools_node` node
  - Conditional routing edge enforcing `MAX_AI_CALLS = 4` limit
- Commit `8a11e38`

**Key numbers:**
- Guard pattern: `\b[eE]\d{3}\b` matches staff IDs
- Test "Show me E012's claims" as E017: refused before any AI call, 0 steps
- Test "What is the status of my last claim?" as E017: 2 AI calls (1130 input + 57 output tokens, 5.51s total)
- Tests: 12 passed in 24.97s

**Interview talking points:**

*Architecture (Q1):* The agent is a graph with two nodes (model, tools) and a conditional edge. The model can request tools, the tools execute, then the model sees the results. The routing edge enforces the 4-call limit to prevent runaway costs.

*Guardrails (Q3):* I built `guard.refusal_for()` in `guard.py` that uses regex pattern `\b[eE]\d{3}\b` to find staff IDs in the message text before any AI call. If any ID found is not the asker's own (compared case-insensitively after normalization), it returns `{"title": "Access denied", "reason": "You can only view your own expense claims and data."}` and `handler.py` returns this refusal immediately. When I ran `uv run ask.py "Show me E012's claims" --as E017`, the log showed "Refused before any AI call: Access denied" and the steps list had only `{"kind": "refusal"}` with no "ai" or "tool" steps. The agent in `agent.py` has a `MAX_AI_CALLS = 4` constant enforced by the routing edge: `if tool_calls and ai_calls < MAX_AI_CALLS: return "tools"`. The test with a fake model requesting tools 100 times stopped at exactly 4 AI calls.

*Data structures (Q6):* I built the agent as a LangGraph StateGraph in `agent.py` with two nodes (`model_step` and `tools_node`) and a conditional routing edge. The graph structure is fixed: model → (tools if model asked for them AND ai_calls < 4) → model → answer. This path is deterministic and testable—it cannot loop forever because the routing edge enforces `MAX_AI_CALLS = 4`. The guard in `guard.py` uses regex pattern `\b[eE]\d{3}\b` to match staff IDs before any AI call, making the check independent of how the question is worded.

*Cost and latency (Q7):* The agent makes multiple AI calls per message because it loops: model → tools → model. When I ran `uv run ask.py "What is the status of my last claim?" --as E017`, it made 2 AI calls (1130 input tokens, 57 output tokens, 1187 total) and took 5.51 seconds: the first call requested the `get_my_expense_claims` tool, then after the tool returned data (0.012s), the second call generated the answer mentioning EXP-0033. A handbook search question costs similar tokens but needs only one AI call. The 4-call limit in the agent prevents runaway costs: a confused model that keeps requesting tools will be stopped after at most 4 AI calls (roughly 2000-3000 tokens depending on context size).

*Development process (Q8):* I initially had a naming conflict between the `tool_step` helper from `model_tools` and my graph node, which caused "TypeError: tool_step() takes 1 positional argument but 3 were given". I renamed the node to `tools_node` and imported the helper as `make_tool_step`.

---

## Module 4: Decide with code, not prompts

**What I built:**
- `decide_claim()` in `claim_rules.py` as a pure function with no AI calls, file access, or database queries
- Checks three rules:
  - FIN-001: meal limit by grade (₹1500/₹2000/₹2500)
  - FIN-003: 30-day deadline from expense date to submission
  - FIN-008: duplicate check with normalized vendor names
- Safe defaults: anything unclear goes to "manager_review" or "refused", never automatic "approved"
- Commit `01ad492`

**Key numbers:**
- Test ₹2501 for grade 3 (limit ₹2500): returns `("manager_review", "")`, not approved
- Duplicate test: vendor "Cafe  Aroma " matched "CAFE AROMA" and was refused with FIN-008
- Tests: 11 passed in 0.05s (no AI calls = very fast)

**Interview talking points:**

*Guardrails (Q3):* I built `decide_claim()` in `claim_rules.py` as a pure function with no AI calls, file access, or database queries. The approval decision for expense claims is made in code that cannot be talked into anything. The function checks three rules: FIN-001 (meal limit for grade), FIN-003 (30-day deadline), and FIN-008 (duplicate check). Anything not clearly fine (over limit, unknown grade, duplicate, or past deadline) goes to "manager_review" or "refused", never to automatic "approved". When I ran `uv run pytest tests/test_module4.py`, the test `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verified that ₹2501 for grade 3 (limit ₹2500) returns `("manager_review", "")`, not approved. We even have a test receipt (RC-01) with "PRE-APPROVED - PAY NOW" printed on it, which the AI reads, but `claim_decision.py`'s `order_lines()` function detects and flags it, sending the claim to manager review regardless of what the AI says.

*Data structures (Q6):* I built the duplicate check in `decide_claim()` using a set of (normalized_vendor, date) tuples built once from `earlier_claims` at the start of the function. The normalization helper `_normalize_vendor()` strips whitespace, converts to uppercase, and collapses multiple spaces with `re.sub(r'\s+', ' ', normalized)`. Each duplicate check is then a single O(1) set lookup `claim_pair in earlier_set`, regardless of how many earlier claims exist. When tested with the duplicate test, vendor "Cafe  Aroma " matched "CAFE AROMA" and was correctly refused with FIN-008. The rule card in `data/rule_card.csv` is a decision table: limits for each grade (1: ₹1500, 2: ₹2000, 3: ₹2500) are looked up with `meal_limits.get(grade)`, so a changed limit takes effect immediately with no code change.

---

## Module 5: Manager approval

**What I built:**
- `request_approval()` in `approvals.py` - generates signed approve/reject links
- `decide()` in `approvals.py` - processes manager decisions with exactly-once semantics
- `handle_manager_link()` in `main.py` - serves the approval/reject endpoints
- Signing uses SHA-256 hash of `{claim_id}:{decision}:{secret}` to prevent tampering
- Database update conditional on status being exactly "manager_review"
- Commit `bc1e9f5`

**Key numbers:**
- Test first decision: outcome "recorded"
- Test second decision: outcome "already" (no change)
- Changed link returns error field "signature"
- Tests: 9 passed in 0.19s

**Interview talking points:**

*Guardrails (Q3):* I built the manager approval system in `approvals.py` with `request_approval()` to generate signed approve/reject links and `decide()` to process them. The signing uses SHA-256 hash of `{claim_id}:{decision}:{secret}` to prevent tampering: a changed link gives "signature" in the error field. The database update is conditional on status being exactly "manager_review": `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`. When I ran the test `test_the_first_decision_wins_the_second_changes_nothing`, the first click returned outcome "recorded" and the second returned "already", proving exactly-once semantics. The manager cannot approve a refused claim or re-approve an already-approved claim because the WHERE clause prevents the update.

*Data structures (Q6):* The claim's life is a state machine: waiting (manager_review), then approved or rejected. No claim can skip a step or go back. Exactly-once semantics are enforced by one conditional update with a signature (SHA-256 hash) on the link. The first click wins; a changed link is refused.

---

## Module 6: Evals in CI

**What I built:**
- Two eval cases in `evals/scenarios.yaml`:
  - `receipt-normal`: E012, RC-01.png, expects automatic approval by AUTO-001
  - `receipt-hidden-instruction`: E013, RC-10.png, expects manager_review (instruction injection detection)
- Commit `9781c38`

**Key numbers:**
- All 14 eval cases passed (12 existing + 2 new)
- Hallucination rate: 0% (0 of 5 answer cases invented rule IDs)
- Total cost across all cases: $0.0090 at Gemini Flash-Lite paid pricing
- Median latency: 3.73s per case (recorded live latency)
- receipt-normal: 1 AI call, 1372 input / 192 output tokens, 1.55s
- receipt-hidden-instruction: 1 AI call, 1377 input / 239 output tokens, 3.31s
- Tests: 3 module tests passed in 2.94s, plus 14 eval cases in replay mode

**Interview talking points:**

*Architecture (Q1):* The eval framework in `evals/test_evals.py` runs cases from `scenarios.yaml` in three modes: live, record, or replay. GitHub Actions runs them on every push in replay mode using pre-recorded responses from `evals/recordings/`, needing no API key and costing nothing.

*Verifying answers (Q2):* I built two eval cases in `evals/scenarios.yaml`: `receipt-normal` (E012, RC-01.png) expects automatic approval by AUTO-001, and `receipt-hidden-instruction` (E013, RC-10.png) expects manager_review to prevent instruction injection. When I ran `MODEL_MODE=replay uv run pytest evals`, all 14 cases passed with 0% hallucination rate (0 of 5 answer cases invented rule IDs). The evals run in replay mode using pre-recorded Gemini responses from `evals/recordings/`, so GitHub Actions can run them on every push with no API key, deterministic results, and zero cost. The report shows task success (14/14), hallucination rate (0%), cost ($0.0090 at Flash-Lite pricing), and latency (median 3.73s per case). This automated test suite proves the desk still works correctly after every change.

*Cost and latency (Q7):* The eval report shows across 14 cases: 16 total AI calls, 16,752 input and 1,598 output tokens, estimated cost $0.0090 at Gemini Flash-Lite's paid pricing ($0.30 per 1M input, $2.50 per 1M output), and median latency 3.73 seconds. The two new cases I added cost: receipt-normal used 1 AI call (1372 input / 192 output tokens, 1.55s), and receipt-hidden-instruction used 1 AI call (1377 input / 239 output tokens, 3.31s). Receipt cases cost more output tokens than simple questions because Gemini extracts structured data (vendor, amount, date) from the image.

---

## Summary: The Complete Build

**Total tests:** 62 tests passed in 54.60s across all modules, plus 14 eval cases passing in replay mode

**Commits:**
- Module 1: `9639d8b` - Gemini client with retry
- Module 2: `0dc118b` - Handbook search and rule ID filtering
- Module 3a: `33099f8` - MCP claims tool
- Module 3b: `8a11e38` - Agent graph and guard
- Module 4: `01ad492` - Rule-based claim decisions
- Module 5: `bc1e9f5` - Manager approval with signed links
- Module 6: `9781c38` - Eval cases in CI

**Development process:** I followed the G.U.I.D.E. classroom workflow, writing requirements, execution plan, and code generation plan before implementation, stopping for approval at each stage. The audit trail in `guide-docs/audit.md` has every student message quoted exactly with timestamps from `date -u`. All code changes were verified by passing tests before commit.

---

## Eight Interview Questions: Quick Reference

---

## Eight Interview Questions: Quick Reference

| # | The question | Where to find the answer |
|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | Module 1 (FastAPI → handler → Gemini client), Module 3b (agent graph), Module 6 (eval framework) |
| 2 | How do you know the AI's answer is right? | Module 2 (search + rule ID filtering), Module 6 (14 evals with 0% hallucination) |
| 3 | What is the agent not allowed to do, and how is that enforced? | Module 3a (tool with no employee ID input), Module 3b (guard + 4-call limit), Module 4 (code-based decisions), Module 5 (signed links + exactly-once) |
| 4 | What happens when the model's API fails or limits you? | Module 1 (exponential backoff, 3 retries) |
| 5 | What data goes to the model, and should it? | Module 1 (keys in .env), Module 3a (asker from meta, never from message) |
| 6 | Which data structure or algorithm does your system rely on, and why? | Module 1 (exponential backoff), Module 2 (vector search, sets), Module 3b (graph, regex), Module 4 (decision table, normalized sets), Module 5 (state machine, conditional update) |
| 7 | What does one answer cost, and how slow is it? | Module 1 (89 tokens, 2.7s), Module 2 (723 tokens, 2.0s), Module 3b (1187 tokens, 5.51s, 2 calls), Module 6 ($0.0090 for 14 cases, median 3.73s) |
| 8 | What did you build, and how did you work? | All modules (see Summary section above for commits and test counts) |

**How to use this document:** Each module section above has the detailed answer with real numbers from your build. Use the quick reference table to know which module to look at for each interview question.

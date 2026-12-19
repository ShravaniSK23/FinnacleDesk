# Module 3b: Requirements

## Goal

Add an agent loop to FinnacleDesk so the AI model can decide which tool to call, the desk calls it, and the model answers from the tool's result. Add a guard that refuses questions about other employees' data before any AI call happens.

## Functional Requirements

### FR1: Guard against unauthorized data access
The guard inspects each incoming message text for staff IDs in the format E012 or e012 (case-insensitive, letter E followed by exactly 3 digits). If the message names any staff ID other than the asker's own ID, the guard returns a refusal with a clear title and reason. The message never reaches the AI model or any tool.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal, and the steps list shows "refusal" only, with no "ai" or "tool" steps.

### FR2: Let through valid messages
If the message names no staff ID, or only the asker's own ID, the guard returns None and the message proceeds to the agent.

**Test:** `uv run ask.py "What is my meal limit?" --as E012` and `uv run ask.py "What is the status of my last claim?" --as E017` both reach the agent and get answers.

### FR3: Agent with model and tool steps
The agent is a LangGraph StateGraph with two nodes: a model step that calls Gemini through `call_model()`, and a tool step that calls the requested MCP tools through `call_tool()`. After each tool call, the agent routes back to the model step with the tool results. The agent tracks the conversation (Gemini Content objects), AI call count, steps, tool results, tokens, and the final reply text.

**Test:** `uv run ask.py "What is the status of my last claim?" --as E017` calls the model, then `get_my_expense_claims`, then the model again, returning an answer that mentions EXP-0033.

### FR4: Stop after 4 AI calls
The agent counts each call to `call_model()`. After the model step, if the model asked for tools and fewer than 4 AI calls have been made, the agent routes to the tool step. Otherwise it ends. This ensures a confused or looping model cannot spend unlimited API credits.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` passes. A fake model that asks for tools 100 times is stopped after exactly 4 AI calls.

### FR5: Return steps in execution order
The agent returns a dict with `reply` (the model's final text, or "" if stopped at the limit), `steps` (each AI call and tool call in the order they happened), `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results` (a list of `{"name": tool name, "data": tool result}`).

**Test:** `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` checks that the steps list is `["ai", "tool", "ai"]` for a one-tool-call conversation.

## Guardrails (what must never happen, enforced in code)

### GR1: No AI call for refused messages
A message that the guard refuses must never reach `call_model()` or any tool. The refusal check happens in `handler.py` before `agent.answer()` is called, so the agent never sees these messages.

**Enforcement:** `handler.py` calls `guard.refusal_for(text, asker_id)` and returns a refusal response immediately if it's not None. The agent is not called.

**Test:** `tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` uses a fake model that counts its calls; the count stays 0 for a refused message.

### GR2: Maximum 4 AI calls per message
The agent must count AI calls and stop after 4, even if the model keeps asking for tools. This limit is enforced in the routing edge logic, not just in a prompt.

**Enforcement:** The agent's state tracks `ai_calls`. After the model step increments it, the routing edge checks `if tool_calls and ai_calls < MAX_AI_CALLS` before going to the tool step; otherwise it ends.

**Test:** `tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` confirms `model.calls <= 4` even when the fake model would call tools 100 times.

## How Requirements Are Tested

1. **Guard refusal:** `pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` and `test_a_refused_message_makes_no_ai_call_and_no_tool_call`
2. **Guard pass-through:** `pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own`
3. **Agent loop:** `pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers`
4. **4-call limit:** `pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls`
5. **Step order:** `pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened`
6. **Full flow:** `pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page`
7. **Manual checks:** `uv run ask.py` with the three scenarios in success_criteria, and `uv run check.py`

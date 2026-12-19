# Module 3b: Execution Plan

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regular expression to find all staff IDs in the format E012 or e012 (case-insensitive, letter E followed by exactly 3 digits).
- If any found ID is not the asker's own ID, return `{"title": "...", "reason": "..."}` with a clear message.
- Otherwise return None.

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import `TypedDict` and define an `AgentState` class with fields: `conversation` (list of Gemini Content), `ai_calls` (int), `steps` (list), `tool_results` (list), `input_tokens`, `output_tokens`, `total_tokens` (all int), and `reply` (str).
- Create a LangGraph `StateGraph[AgentState]`.
- Add a `model_step` node that:
  - Calls `list_tools(session)` and `call_model(state["conversation"], tools)`.
  - Appends the model's Content to the conversation.
  - Increments `ai_calls`.
  - Adds token counts to the totals.
  - Appends an `ai_step()` to the steps list.
  - If the model returned text (not just tool calls), saves it to `reply`.
- Add a `tool_step` node that:
  - For each tool call from the model, calls `call_tool(session, name, arguments, asker_id)` and records the result.
  - Appends a `tool_step()` to the steps list for each tool.
  - Appends the tool results list to `tool_results`.
  - Appends a `tool_reply(calls_and_results)` Content to the conversation.
- Add a routing edge from `model_step` that:
  - Goes to `tool_step` if the model asked for tools AND `ai_calls < MAX_AI_CALLS`.
  - Otherwise goes to `END`.
- Add an edge from `tool_step` back to `model_step`.
- Set `model_step` as the entry point.
- Compile the graph and invoke it with initial state: conversation starting with the user's message, all counters at 0.
- Return the final state as a dict with the required fields.

## Tests

The existing test file `tests/test_module3b.py` covers all scenarios. No new tests are needed, but I can add extra tests in a separate file if useful for debugging.

## What This Plan Will NOT Do

This module will NOT implement:
- Conversation memory (keeping history across multiple messages)
- Questions back to the user (asking for clarification)
- An allow-list of which employees can see which data (YAML config)
- Streaming responses to the UI
- Support for image messages in the agent

These features are in the full production build, but are outside this module's scope.

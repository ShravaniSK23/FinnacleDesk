# Module 3b: Code Generation Plan

## Step 1: Implement guard.refusal_for()
- [x] Import `re` for regular expression matching.
- [x] Define a regex pattern for staff IDs: `r'\b[eE]\d{3}\b'` (word boundary, letter E case-insensitive, exactly 3 digits, word boundary).
- [x] Use `re.findall()` to find all staff IDs in the message text.
- [x] Convert both the found IDs and the asker_id to uppercase for comparison.
- [x] Check if any found ID (uppercased) is different from the asker's ID (uppercased).
- [x] If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims and data."}`.
- [x] Otherwise return None.

## Step 2: Set up agent.py imports and constants
- [x] Import `TypedDict` from `typing`.
- [x] Import `StateGraph, END` from `langgraph.graph`.
- [x] Import `types` from `google.genai` for Content objects.
- [x] Import `ClientSession` from `mcp`.
- [x] Import the helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`.
- [x] Keep the existing `MAX_AI_CALLS = 4`.

## Step 3: Define AgentState TypedDict
- [x] Create a `class AgentState(TypedDict)` with fields:
  - `conversation`: list (Gemini Content objects)
  - `ai_calls`: int
  - `steps`: list (the "What I did" lines)
  - `tool_results`: list (each tool's name and data)
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `reply`: str (the final answer text)

## Step 4: Implement model_step function
- [x] Define `async def model_step(state: AgentState) -> AgentState`.
- [x] Get `session` from the state (needs to be passed through; will add to state dict).
- [x] Call `tools = await list_tools(session)`.
- [x] Call `result = await call_model(state["conversation"], tools)`.
- [x] Append `result["content"]` to `state["conversation"]`.
- [x] Increment `state["ai_calls"]` by 1.
- [x] Add `result["usage_metadata"]["input_tokens"]` to `state["input_tokens"]`.
- [x] Add `result["usage_metadata"]["output_tokens"]` to `state["output_tokens"]`.
- [x] Add `result["usage_metadata"]["total_tokens"]` to `state["total_tokens"]`.
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`.
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`.
- [x] Store `result["tool_calls"]` in state for the routing edge to check.
- [x] Return the updated state.

## Step 5: Implement tool_step function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`.
- [x] Get `session` and `asker_id` from state.
- [x] Get the tool calls from state (stored by model_step).
- [x] For each tool call:
  - Call `result = await call_tool(session, call.name, dict(call.args), asker_id)` (wrapped in try/except to catch errors).
  - Append `tool_step(call.name, result, seconds)` to `state["steps"]`.
  - Append `{"name": call.name, "data": result}` to `state["tool_results"]`.
  - Collect `(call, result)` for tool_reply.
- [x] Create `reply_content = tool_reply(calls_and_results)`.
- [x] Append `reply_content` to `state["conversation"]`.
- [x] Return the updated state.

## Step 6: Implement routing edge logic
- [x] Define `def should_continue(state: AgentState) -> str`.
- [x] Get the tool calls from state (stored by model_step).
- [x] If `tool_calls` is not empty AND `state["ai_calls"] < MAX_AI_CALLS`, return `"tools"`.
- [x] Otherwise return `END`.

## Step 7: Build and compile the LangGraph
- [x] Create `graph = StateGraph(AgentState)`.
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`.
- [x] Add edges: `graph.add_conditional_edge("model", should_continue, {"tools": "tools", END: END})`.
- [x] Add edge: `graph.add_edge("tools", "model")`.
- [x] Set entry point: `graph.set_entry_point("model")`.
- [x] Compile: `app = graph.compile()`.

## Step 8: Implement answer() function
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`.
- [x] Create the initial user message: `types.Content(role="user", parts=[types.Part(text=text)])`.
- [x] Create the initial state dict with:
  - `conversation`: [user_message]
  - `ai_calls`: 0
  - `steps`: []
  - `tool_results`: []
  - `input_tokens`, `output_tokens`, `total_tokens`: 0
  - `reply`: ""
  - `session`: session (pass through for the nodes)
  - `asker_id`: asker_id (pass through for the nodes)
- [x] Invoke the graph: `final_state = await app.ainvoke(initial_state)`.
- [x] Return a dict with the required fields from final_state: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`.

## Step 9: Handle session and asker_id in state
- [x] Adjust AgentState to include `session` and `asker_id` fields (or pass them through without typing).
- [x] Ensure model_step and tool_step can access these from state.

## Step 10: Add timing for tool calls
- [x] In tool_step, use `time.time()` to measure how long each tool call takes.
- [x] Import `time` at the top of agent.py.
- [x] Pass the elapsed seconds to `tool_step()` helper.

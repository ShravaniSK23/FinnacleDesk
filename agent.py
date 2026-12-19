"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent's conversation loop."""
    conversation: list  # Gemini Content objects
    ai_calls: int
    steps: list  # "What I did" entries
    tool_results: list  # {"name": tool name, "data": tool result}
    input_tokens: int
    output_tokens: int
    total_tokens: int
    reply: str  # the final answer text
    # Pass-through fields (not strictly typed, but needed by nodes)
    session: ClientSession
    asker_id: str
    tool_calls: list  # stores the model's tool requests for the routing edge


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the current conversation and available tools."""
    session = state["session"]
    tools = await list_tools(session)
    result = await call_model(state["conversation"], tools)
    
    # Update conversation with the model's response
    state["conversation"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Add token counts
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Add the AI step to the steps list
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # If the model returned text, save it as the reply
    if result["text"]:
        state["reply"] = result["text"]
    
    # Store tool calls for the routing edge
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tools_node(state: AgentState) -> AgentState:
    """Call the requested tools and add their results to the conversation."""
    session = state["session"]
    asker_id = state["asker_id"]
    tool_calls = state["tool_calls"]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, dict(call.args), asker_id)
        except Exception as e:
            result = e
        seconds = time.time() - start
        
        # Add the tool step to the steps list
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # Add to tool_results
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Collect for tool_reply
        calls_and_results.append((call, result))
    
    # Add the tool results to the conversation
    reply_content = tool_reply(calls_and_results)
    state["conversation"].append(reply_content)
    
    return state


def should_continue(state: AgentState) -> str:
    """Route to tools if the model asked for them and we haven't hit the limit, otherwise end."""
    tool_calls = state.get("tool_calls", [])
    ai_calls = state["ai_calls"]
    
    if tool_calls and ai_calls < MAX_AI_CALLS:
        return "tools"
    else:
        return END


# Build the LangGraph
graph = StateGraph(AgentState)
graph.add_node("model", model_step)
graph.add_node("tools", tools_node)
graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "model")
graph.set_entry_point("model")
app = graph.compile()


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Create the initial user message
    user_message = types.Content(role="user", parts=[types.Part(text=text)])
    
    # Initialize state
    initial_state = {
        "conversation": [user_message],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "session": session,
        "asker_id": asker_id,
        "tool_calls": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

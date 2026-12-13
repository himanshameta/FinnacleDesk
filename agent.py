"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State schema for the agent graph."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    tool_calls: list
    input_tokens: int
    output_tokens: int
    total_tokens: int
    reply: str
    tool_results: list[dict]
    # Additional fields needed by nodes but not returned
    session: ClientSession
    asker_id: str
    tools: list[dict]


async def model_step(state: AgentState) -> dict:
    """Call the AI model with the current conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Update conversation with the model's response
    conversation = state["conversation"] + [result["content"]]
    
    # Increment AI call counter
    ai_calls = state["ai_calls"] + 1
    
    # Add AI step to the steps list
    steps = state["steps"] + [ai_step(ai_calls, result)]
    
    # Update token counts
    usage = result["usage_metadata"]
    input_tokens = state["input_tokens"] + usage["input_tokens"]
    output_tokens = state["output_tokens"] + usage["output_tokens"]
    total_tokens = state["total_tokens"] + usage["total_tokens"]
    
    # Store tool calls if any
    tool_calls = result["tool_calls"]
    
    # Update reply if the model provided text
    reply = result["text"] if result["text"] else state["reply"]
    
    return {
        "conversation": conversation,
        "steps": steps,
        "ai_calls": ai_calls,
        "tool_calls": tool_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "reply": reply,
    }


async def tool_step(state: AgentState) -> dict:
    """Execute the requested tools and add results to conversation."""
    calls_and_results = []
    tool_results = list(state["tool_results"])  # Copy existing results
    steps = list(state["steps"])  # Copy existing steps
    
    for call in state["tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Add tool step
        steps.append(make_tool_step(call.name, result, seconds))
        
        # Store tool result
        if not isinstance(result, Exception):
            tool_results.append({"name": call.name, "data": result})
        
        # Collect for tool_reply
        calls_and_results.append((call, result))
    
    # Add tool results to conversation
    conversation = state["conversation"] + [tool_reply(calls_and_results)]
    
    return {
        "conversation": conversation,
        "steps": steps,
        "tool_calls": [],  # Clear processed tool calls
        "tool_results": tool_results,
    }


def should_continue(state: AgentState) -> str:
    """Routing edge: continue to tools if requested and under budget, else end."""
    if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
        return "tool_step"
    return END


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
    # Get available tools
    tools = await list_tools(session)
    
    # Initialize state
    initial_state = AgentState(
        conversation=[types.Content(role="user", parts=[types.Part(text=text)])],
        steps=[],
        ai_calls=0,
        tool_calls=[],
        input_tokens=0,
        output_tokens=0,
        total_tokens=0,
        reply="",
        tool_results=[],
        session=session,
        asker_id=asker_id,
        tools=tools,
    )
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", should_continue)
    graph.add_edge("tool_step", "model_step")
    
    # Compile and run
    app = graph.compile()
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

# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module for regex matching
- [x] Define regex pattern `r"\b[eE]\d{3}\b"` to match staff IDs (E or e, followed by exactly 3 digits, word boundaries)
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Loop through found IDs and compare each (case-insensitive) with asker_id
- [x] If any ID is different from asker_id, return `{"title": "Access Denied", "reason": "You can only view your own information."}`
- [x] If no different IDs found, return `None`
- [x] Remove the `NotImplementedError` placeholder

## Step 2: Set up agent.answer() structure
- [x] Import necessary types: `TypedDict` from typing, `StateGraph`, `END` from langgraph.graph
- [x] Import `types` from google.genai for Content/Part objects
- [x] Import the helper functions from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define the state schema as a TypedDict with all required fields (conversation, steps, ai_calls, tool_calls, tokens, reply, tool_results)
- [x] Remove the `NotImplementedError` placeholder

## Step 3: Implement model_step node
- [x] Create async function `model_step(state)` that takes the current state
- [x] Call `await call_model(state["conversation"], state["tools"])` 
- [x] Extract result: content, text, tool_calls, usage_metadata
- [x] Append the model's content to conversation list
- [x] Increment ai_calls counter by 1
- [x] Create ai_step and append to steps list
- [x] Add usage_metadata tokens to running totals (input_tokens, output_tokens, total_tokens)
- [x] Store tool_calls in state (or empty list if none)
- [x] If text is present, update reply with the text
- [x] Return dict with updated state fields

## Step 4: Implement tool_step node
- [x] Create async function `tool_step(state)` that takes the current state
- [x] Initialize empty list for calls_and_results
- [x] Loop through state["tool_calls"]
- [x] For each tool call, time the execution and call `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
- [x] Catch exceptions and store as result if tool fails
- [x] Create tool_step dict and append to steps list
- [x] Store tool result in tool_results list as `{"name": call.name, "data": result}`
- [x] Append (call, result) tuple to calls_and_results
- [x] After loop, create tool_reply message and append to conversation
- [x] Clear tool_calls list (they've been processed)
- [x] Return dict with updated state fields

## Step 5: Implement routing edge
- [x] Create function `should_continue(state)` that takes current state
- [x] Check if state["tool_calls"] is not empty AND state["ai_calls"] < MAX_AI_CALLS
- [x] If true, return "tool_step" (string)
- [x] Otherwise return END (constant from langgraph.graph)
- [x] This function only reads state and returns a destination - no state changes

## Step 6: Build and invoke the StateGraph
- [x] Get tools list at start: `tools = await list_tools(session)`
- [x] Create initial state dict with:
  - conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - steps: empty list
  - ai_calls: 0
  - tool_calls: empty list
  - input_tokens, output_tokens, total_tokens: all 0
  - reply: empty string
  - tool_results: empty list
  - Plus: session, asker_id, and tools (needed by nodes but not returned)
- [x] Create StateGraph with the state schema
- [x] Add model_step node: `graph.add_node("model_step", model_step)`
- [x] Add tool_step node: `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", should_continue)`
- [x] Add edge from tool_step back to model: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with reply, steps, ai_calls, tokens, and tool_results from final_state

## Step 7: Run tests and verify
- [x] Run `uv run pytest tests/test_module3b.py` - all tests must pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - check for FIN-001 citation
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` - check for EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` - verify refusal with no AI/tool steps
- [x] Run `uv run check.py` - all checks must pass

## Notes
- State changes happen by returning dicts from nodes, not by mutating the state parameter
- The routing edge only returns a string (next node name) or END, never modifies state
- Each node receives a copy of state and returns updates as a dict
- LangGraph merges the returned dict into the state automatically

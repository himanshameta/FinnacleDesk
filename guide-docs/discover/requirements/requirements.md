# Requirements - Module 3b: Guard and Agent

## Goal
Add a privacy guard and an AI agent to FinnacleDesk. The guard refuses questions about other employees' data before any AI call happens. The agent runs a loop where the AI model decides which tools to call, the desk executes them, and the model answers from the results. Two guardrails are enforced in code: no access to others' data, and a 4-call budget limit.

## Functional Requirements

### FR1: Guard detects and refuses other employee IDs
`guard.refusal_for(text, asker_id)` searches the message text for staff IDs in the format E followed by 3 digits (case-insensitive: E012 or e012). If any found ID is different from the asker's ID, return `{"title": "...", "reason": "..."}` with a clear privacy message. If no IDs are found, or only the asker's own ID appears, return `None` to allow the message through.

**Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims", "show me e012's claims", "What did E013 claim?" are all refused when asker is E017. `test_the_guard_lets_through_no_id_or_the_askers_own` verifies messages with no ID or the asker's own ID return None.

### FR2: Guard runs before any AI call
`handler.py` already calls the guard first. A refused message gets a refusal step, never reaches the AI model, and never calls any tools.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017 through the full handler, verifies the fake model's call count is 0, and checks steps contain only "refusal".

### FR3: Agent is a LangGraph StateGraph with model and tool nodes
`agent.answer(session, text, asker_id)` builds a StateGraph with two nodes: `model_step` calls the AI model, `tool_step` calls requested tools. A routing edge after the model node goes to the tool node if tools were requested (and AI calls < 4), or to END otherwise. After the tool node, an edge goes back to the model node.

**Test:** `test_the_agent_calls_the_tool_then_answers` verifies the reply appears (proving state is changed in nodes, not edges), AI calls = 2, and E017's tool results contain only EXP-0033.

### FR4: Agent stops after 4 AI calls maximum
The model node counts calls to `call_model()`. After the 4th call, the routing edge goes to END even if the model requested more tools. This prevents a confused model from looping and spending money.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times, confirms the real call count is at most 4, and `result["ai_calls"] <= 4`.

### FR5: Agent returns reply, steps, tokens and tool results
The agent returns a dict with:
- `reply`: the model's final text answer (empty string "" if stopped at 4 calls without an answer)
- `steps`: list of dicts in execution order, each from `ai_step()` or `tool_step()`
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `tool_results`: list of `{"name": tool_name, "data": result}` for every tool call, in order

**Test:** `test_the_steps_are_in_the_order_they_happened` checks step kinds are `["ai", "tool", "ai"]`. `test_the_tokens_are_added_up` verifies input=200, output=40, total=240 when two AI calls each have USAGE = {input:100, output:20, total:120}.

### FR6: Agent uses given helper functions only
The agent calls `list_tools(session)` once at the start, `call_model(contents, tools)` for each AI turn, `call_tool(session, name, arguments, asker_id)` for each tool, and `tool_reply(calls_and_results)` to format tool results for the next AI call. It uses `ai_step(number, result)` and `tool_step(name, result, seconds)` to build the steps list.

**Test:** Manual review that imports and calls match model_tools.py signatures.

## Guardrails

### G1: Privacy - Other employees' data is refused in code
The guard uses a regex pattern `r"\b[eE]\d{3}\b"` to find staff IDs. If any matched ID differs from `asker_id` (case-insensitive comparison), the message is refused immediately. The AI model never sees the question, so it cannot be tricked into answering it. This is safer than a prompt instruction, which a clever user might talk the model around.

**How enforced:** `guard.refusal_for()` checks in Python code before `agent.answer()` runs. `handler.py` already does this in the right order.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` proves refused messages never reach the model.

### G2: Cost - Agent stops after 4 AI calls
The state tracks `ai_calls` (incremented in the model node). The routing edge checks `if state["ai_calls"] >= MAX_AI_CALLS` and goes to END. This guarantees at most 4 Gemini API calls per message, even if the model keeps requesting tools due to a bug or confusion.

**How enforced:** Conditional logic in the routing edge function: `return "tool_step" if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS else END`.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a model that never stops asking for tools, confirms real calls <= 4.

### G3: LangGraph correctness - State changes only in nodes
LangGraph applies state updates returned from node functions, but ignores changes made inside edge functions. If an edge modifies state directly, the graph's final state won't include those changes, leaving fields like `reply` empty. The agent must update state by returning a dict from each node.

**How enforced:** Model and tool nodes return dicts with state updates. The routing edge only returns a string (the next node name).

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that `result["reply"]` is not empty, which would happen if state were changed in an edge.

## Implementation Constraints

- **File changes:** Only `guard.py` and `agent.py` change. The given files (`mcp_runtime.py`, `model_tools.py`, `handler.py`) and the locked test file stay unchanged.
- **Library versions:** `langgraph==1.2.16` as pinned in pyproject.toml.
- **LangGraph structure:** Use `StateGraph` with `TypedDict` state schema. Add nodes with `.add_node()`, set entry point with `.set_entry_point()`, add edges with `.add_edge()` and conditional edges with `.add_conditional_edges()`. Compile with `.compile()` and invoke with `.invoke(initial_state)`.
- **Conversation:** Start with `[types.Content(role="user", parts=[types.Part(text=text)])]`. Append the model's returned content after each AI call. After tools run, append the result from `tool_reply()`.
- **Async execution:** `agent.answer()` is async. Use `await` for `list_tools()`, `call_model()`, and `call_tool()`.

## Success Criteria

1. `uv run pytest tests/test_module3b.py` - all tests pass, including the two-messages-in-a-row test through the chat route
2. `uv run ask.py "What is my meal limit?" --as E012` - answer cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - answer mentions only EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - refused with no AI or tool steps
5. `uv run check.py` - all checks pass

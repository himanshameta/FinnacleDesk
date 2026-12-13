# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**What:** Implement `refusal_for(text, asker_id)` function.

**Why:** Enforces privacy by detecting and refusing questions about other employees' data before any AI call happens.

**How:** 
- Use regex `r"\b[eE]\d{3}\b"` to find all staff IDs in the message text
- Extract all matches and compare each (case-insensitive) with the asker's ID
- If any match is different from asker_id, return `{"title": "Access Denied", "reason": "You can only view your own information."}`
- Otherwise return `None`

### 2. `agent.py`
**What:** Implement `answer(session, text, asker_id)` function as a LangGraph StateGraph.

**Why:** Creates the AI agent loop where the model decides which tools to call, the desk executes them, and the model answers from the results.

**How:**
- Define a state TypedDict with: conversation (list), steps (list), ai_calls (int), tool_calls (list), input_tokens, output_tokens, total_tokens, reply (str), tool_results (list)
- Create two node functions:
  - `model_step`: calls `call_model()`, appends content to conversation, increments ai_calls, adds ai_step, updates tokens, stores tool_calls if any, updates reply if text present
  - `tool_step`: calls each tool with `call_tool()`, appends tool_step for each, stores results, appends tool_reply() to conversation
- Create routing edge function that checks if tool_calls exist and ai_calls < 4 to decide next node
- Build StateGraph: add nodes, set entry point to model_step, add conditional edge from model_step, add edge from tool_step back to model_step
- Compile and invoke with initial state containing the user's message
- Return final state with reply, steps, counts, and tool_results

## Tests to Write

No new test files needed. The module's locked tests in `tests/test_module3b.py` cover:
- Guard refuses other employee IDs
- Guard allows asker's own ID or no ID
- Refused messages make no AI or tool calls
- Agent calls tools then answers
- Steps are in order
- Tokens are summed correctly
- Agent stops after 4 AI calls
- Two messages in a row through the chat route

## What We Will NOT Do

- **Conversation memory:** Each message is independent; no context from previous messages
- **Questions back to user:** Agent doesn't ask clarifying questions
- **Allow-list configuration:** No YAML file for which employees can query what
- **Additional guardrails:** Only the two specified (privacy and cost limit)
- **Custom tools:** Only use existing MCP tools (search_handbook, get_my_expense_claims)
- **Error recovery strategies:** If a tool fails, we pass the error to the model; no retry logic
- **Streaming responses:** Return the complete answer after all steps finish
- **Logging configuration:** Use existing logging setup from handler.py

## Implementation Order

1. **First:** Implement `guard.refusal_for()` - simpler function, no dependencies
2. **Second:** Implement `agent.answer()` - depends on understanding the graph structure
3. **Third:** Run all tests and verify success criteria

## Verification Steps

After implementation:
1. Run `uv run pytest tests/test_module3b.py` - all tests must pass
2. Run the three ask.py scenarios from success criteria
3. Run `uv run check.py` - all checks must pass
4. Verify through the chat page route that two sequential messages work

This is a focused module: two functions, well-defined behavior, comprehensive tests already written.

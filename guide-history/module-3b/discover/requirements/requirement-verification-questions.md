# Requirement Verification Questions - Module 3b

## Q1: Staff ID Pattern Match
When checking for another employee's ID in a message, should the guard match only the exact format "E" followed by digits (like E012, E017), or should it also match variations?

A. Match only the exact pattern: letter E (upper or lowercase) followed by exactly 3 digits
B. Match E followed by any number of digits (E1, E12, E012, E0123 all match)
C. Match common typos like "E 012" (with space) or "E-012" (with hyphen)
D. Other (please describe)

**Recommended:** A - The CSV shows staff IDs as E followed by 3 digits. We should match E012 and e012 (case-insensitive) but not E12 or E0123.

**Reasoning:** The task says "for example E012 or e012" and the employees.csv shows all IDs follow this pattern exactly.

[Answer]: A

---

## Q2: Multiple Staff IDs in One Message
If a message mentions multiple staff IDs (e.g., "Compare E012's and E013's claims"), should the guard:

A. Refuse if ANY staff ID mentioned is not the asker's ID
B. Refuse only if ALL staff IDs mentioned are different from the asker's
C. Allow it if at least one of the IDs is the asker's own
D. Other (please describe)

**Recommended:** A - Refuse if any mentioned ID is not the asker's. This is the safest privacy approach.

**Reasoning:** The requirement says "if the message names a staff ID other than the asker's", which means any other ID should trigger refusal.

[Answer]: A

---

## Q3: Agent Loop Control
The agent must stop after 4 AI calls. When should this count start and what counts as an "AI call"?

A. Count every call to `call_model()`, starting from 1 when the agent begins
B. Count only AI calls that request tools, not the final answer call
C. Count AI calls and tool calls together (4 total operations)
D. Other (please describe)

**Recommended:** A - Every `call_model()` counts, up to 4 maximum. This matches the test which checks `model.calls <= 4`.

**Reasoning:** The requirement says "stops after 4 AI calls", and the test `test_the_agent_stops_after_four_ai_calls` checks `model.calls <= agent.MAX_AI_CALLS == 4`.

[Answer]: A

---

## Q4: State Management in LangGraph
The task emphasizes "change state only inside the steps (nodes)". What should the routing edge function do?

A. Only return the name of the next node (or END), no state changes
B. Return the next node name and can read state but must not modify it
C. Can modify state but only for routing decisions
D. Other (please describe)

**Recommended:** B - The edge reads the state to decide where to go next, but returns only a node name. LangGraph applies state changes only from nodes.

**Reasoning:** The rule says "LangGraph ignores any state an edge changes, which leaves the reply empty", so edges must only route.

[Answer]: B

---

## Q5: Steps Recording Order
The agent must return steps "in the order they happened". Should steps be:

A. Appended to a list during each node's execution (AI step in model node, tool step in tool node)
B. Collected after the graph completes and sorted by timestamp
C. Built at the end based on the conversation history
D. Other (please describe)

**Recommended:** A - Each node appends its step to the state's steps list as it runs, so the order is naturally preserved.

**Reasoning:** The test `test_the_steps_are_in_the_order_they_happened` expects `["ai", "tool", "ai"]` which shows the natural execution order.

[Answer]: A

---

## Q6: Tool Results Format
The agent must return `tool_results` as a list of `{"name": tool name, "data": what the tool returned}`. Should this:

A. Store every tool call's result, even if the same tool is called multiple times
B. Store only the most recent result for each unique tool name
C. Store tool results only for successful calls, skip errors
D. Other (please describe)

**Recommended:** A - Store every tool call result in order. Each call is separate even if it's the same tool.

**Reasoning:** The handler.py uses tool_results to find handbook citations across all search_handbook calls, suggesting all results matter.

[Answer]: A

---

## Assumptions

1. **Employee ID format is consistent**: All staff IDs in the system follow the pattern of one letter 'E' followed by exactly 3 digits (E012, E017, etc.), as shown in employees.csv.

2. **Case-insensitive matching**: Users might type "e012" instead of "E012", so the guard should match both uppercase and lowercase versions.

3. **Partial IDs don't match**: Text like "Show me E12's claims" should NOT be refused because E12 is not a valid staff ID format (missing the leading zero).

4. **No conversation memory needed**: Each message is independent. The agent doesn't need to remember previous messages (the task explicitly says "conversation memory" is not part of this module).

5. **Tool errors don't stop the agent**: If a tool call fails, the agent should continue and can make another AI call, as long as the total AI calls stay under 4.

6. **The agent returns a reply even if stopped at the limit**: If 4 AI calls are made and the model hasn't provided a final text answer, return reply as "" (empty string) but still return all the steps and accumulated tokens.


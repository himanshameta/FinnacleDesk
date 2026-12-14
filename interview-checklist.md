# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1 - Layered Architecture; Chat UI in frontend sends request to FastAPI in backend where it is passed to handler.py which queries the Gemini LLM API through gemini_client.py. All layers manage different parts of the workflow of the application, hence many parts to handle each functionality of the system.
Module 3a - We add a MCP server for the application to access employee expense claims. Instead of directly accessing files, we allow the application to access external data through MCP tools.
Module 3b - LangGraph was added to manage interactions between AI Model API and the MCP tools. A LangGraph workflow initaites after a request is approved by the guard. The result is then passed back to the Model to generate the final answer, while the guardrail handles security. 

2. Module 2 - Handbook is used to verify Gemini LLM's repsonse which was retrieved by handbook_search.py.

3. Module 3a - AI Model must ensure that employee expense claims remain confidential, that no other employee shall be able to access someone else's claim. We use MCP context request to make sure the model cannot retrieve expense claims simply from employee IDs.
Module 3b - A separate guardrail was implemented to make sure that an employee shall not have access to the expense claim information of another employees. Each message is limited to a maximum of 4 gemini API calls.
Module 4 - The model should not be allowed to approve an expense claim. Incase of unknown employee grade or exceeding limit, the model should not be allowed to approve.
Module 5 - Agent should make sure that no one can forge or modify links to obtain unauthorized access. Model cannot allow race condition or duplication of access.

4. Module 1 - The application is designed to query the LLM API for a total of 3 attempts along with exponential backoffs. If API remains unresponsive, an error is generated which then prompts the user to try again.

5. Module 1 - User's prompt along with set of instructions that govern the behaviour of the chatbot, are given to the model. Other information is not sent to the model.
Module 3a - Employee data is verifies via metadata. Synthetic client expense data is sent to the model, and no other information.

6. Module 2 - Vector similarity search is used to convert questions into numerical forms known as embeddings. It uses conecpts including vectors and cosine distances to retrieve most relevant infromation.
Module 3b - A standard directed graph is the implementation data structure for LangGraph's StateGraph. It consists of steps, routing logic and edges to implement various functionalities of the system.
Module 4 - Python set is used for duplicate detection, along with a decision algorithm.
Module 5 - We have implemented HMAC-SHA256 digital signature to ensure security of the application and SQL queries for the backend logic to ensure security.

7. Module 1 - After prompting the finnacledesk chatbot, the response took 1.5s to generate using 54 tokens. The tokens are counted from gemini's actual response, and langsmith tracks costs for the API.
Module 2 - One gemini API call along with time taken to access handbook.
Module 3a - Depends on the number of model calls by MCP.
Module 3b - Due to MCP and additional agent, tool interactions are increased causing more API calls (capped at 4).
Module 4 - No additional API calls. The testing for the receipt took 1623 tokens and processed in 0.3s.

8. Module 1 - I worked on integrating gemini LLM API in the system inorder to make the finnacledesk chatbot as well as the funcionality to montior API usage.
Module 2 - I implemented the core RAG logic for the application using google's chroma Vector-DB. This was done by developing the method for split_index.py() and other relevant methods.
Module 3a - I worked on configuring employee expense claim information for finnacledesk through MCP tools. Employee information was deduced from metadata rather than tool arguements.
Module 3b - I worked on implementing guardrails for the chatbot as well as LangGraph agent to orchestrate Gemini API and MCP interactions. 
Module 4 - I worked on building file uploads and assessment in our chatbot. I configured the decision algorithm for the rules as well as sets for duplicate detection.
Module 5 - I worked on handling the overall security of the system by implementing digital sugnatures, hashing, and other security configurations to make the system secure.
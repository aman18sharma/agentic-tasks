 # Agentic Tasks

A collection of hands-on LangGraph and LangChain experiments and exercises.

| Day | Date | Project | Today's Task | Output to Show | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 02-Dec-26 | P11 | Install Python 3.11+, VS Code and Git. Create a virtual environment, install langgraph + langchain, put your API key in .env, and get your first reply from the model. | `hello_llm.py` prints a reply | Complete |
| 2 | 03-Dec-26 | P11 | Build a 2-node graph with a State (TypedDict): node 1 cleans the question, node 2 asks the LLM. Save a picture of the graph. | `first_graph.py` + graph picture | Complete |
| 3 | 04-Dec-26 | P11 | Build a router graph that sends 'math', 'IT' and 'general' questions to different nodes. Then read your project brief and sketch your project graph on paper. | `router_graph.py` + paper sketch | Complete |
| 4 | 07-Dec-26 | P11 | Build an agent with 2 tools (calculator, get_time) by hand in LangGraph, then rebuild it with create_agent and compare. | `tool_agent.py` (both versions) | Complete |
| 5 | 08-Dec-26 | P11 | Add memory (InMemorySaver + thread_id) to your Day-4 agent. Write DESIGN.md for your project: graph sketch, state fields, nodes, tools, test data. | `memory_agent.py` + `DESIGN.md` | Completed |
| 6 | 09-Dec-26 | P11 | Mini-exercise (30 min): search tool over 3 documents.<br>Project: Download the Chinook SQLite database. Build list_tables and get_schema tools; the agent describes the database. | Skeleton runs start to end | Completed |
| 7 | 10-Dec-26 | P11 | Project: Add a write-SQL node, a check_query node and run_query; on error, loop back and fix (max 3 tries). | Main flow works + 2-min recording | Completed |
| 8 | 11-Dec-26 | P11 | Project: Block INSERT / UPDATE / DELETE / DROP; ask a person to approve any query that returns more than 1,000 rows. | Approval step works (screenshot / log) | Completed |
| 9 | 14-Dec-26 | P11 | Project: Run the 10 benchmark questions; record right / wrong and the number of retries. | `TEST_RESULTS.md` (10 cases) In Progress |
| 10 | 15-Dec-26 | P11 | Finish your README and rehearse.<br>Demo: Answer 3 audience questions about the music store. | Final repo + README + live demo | Not Started

## Project Structure

```text
agentic-tasks/
├── 02-Dec-2026/
│   ├── hello_llm.py          # Basic LLM invocation example
│   └── hello_llm_output.png
├── 03-Dec-2026/
│   ├── graph_state.py        # LangGraph state management example
│   └── my_langgraph.png
├── 04-Dec-2026/
│   ├── router_graph.py       # Conditional routing in LangGraph
│   └── router_graph.png
├── 07-Dec-2026/
│   ├── create_agent_with_tool.py   # Agent creation with tools
│   ├── create_agent_with_tool.png
│   ├── tool_agent.py               # Tool-calling agent graph
│   ├── tool_agent.png
│   ├── tools.py                    # Custom tool definitions
│   └── ouptut.png
├── 08-Dec-2026/
│   ├── memory_agent.py             # Conversational memory agent with InMemorySaver
│   ├── memory_assistent_flow.png
│   ├── DESIGN.md                   # Memory agent design notes
│   └── output.png
├── 09-Dec-2026/
│   ├── sql_database_agent.py       # SQL database agent
│   ├── custom_tools.py             # Custom SQL tools
│   ├── sql_database_agent.png
│   └── output.png
├── 10-Dec-2026/
│   ├── chinook_sql_agent.py        # Chinook SQLite agent
│   ├── nodes.py                    # Graph node definitions
│   ├── sample_question.md          # Sample SQL questions
│   ├── sql_nodes.png
│   └── __init__.py
├── 11-Dec-2026/
│   ├── guarded_sql_agent.py        # Guarded SQL agent with validation
│   ├── sql_guardrails.py           # SQL guardrail checks
│   ├── nodes.py                    # Graph node definitions
│   ├── state.py                    # Graph state schema
│   ├── state_nodes.py              # State-aware node functions
│   ├── guarded_sql_agent.png
│   ├── output.png
│   └── output2.png
├── .env.example              # Environment variable template
├── main_handler.py
└── requirements.txt          # Python dependencies
```

## Setup

1. **Create and activate a virtual environment** (if not already active):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. **Install dependencies**:

   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:

   Copy `.env.example` to `.env` and fill in your API keys and model names:

   ```powershell
   Copy-Item .env.example .env
   ```

   Required variables in `.env`:
   - `GOOGLE_API_KEY`
   - `GOOGLE_MODEL_NAME`
   - `GROQ_API_KEY`
   - `GROQ_MODEL_NAME`

## Running Examples

Run any script directly from the repository root:

```powershell
python 02-Dec-2026/hello_llm.py
python 03-Dec-2026/graph_state.py
python 04-Dec-2026/router_graph.py
python 07-Dec-2026/create_agent_with_tool.py
python 07-Dec-2026/tool_agent.py
python 08-Dec-2026/memory_agent.py
python 09-Dec-2026/sql_database_agent.py
python 10-Dec-2026/chinook_sql_agent.py
python 11-Dec-2026/guarded_sql_agent.py
```

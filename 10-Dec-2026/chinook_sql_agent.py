import os
from pathlib import Path
from typing import Literal
from sqlalchemy import create_engine, inspect
from langgraph.graph import END, START, StateGraph
from langchain_community.utilities import SQLDatabase
from nodes import Nodes, SQLAgentState

MAX_TRIES = 3

DB_PATH = os.getenv("CHINOOK_DB_PATH")

def database_path() -> str:
    BASE_DIR = Path(__file__).resolve().parent
    PROJECT_ROOT = BASE_DIR.parent
    DEFAULT_DB = PROJECT_ROOT / DB_PATH

    return DEFAULT_DB

db = SQLDatabase.from_uri(f"sqlite:///{database_path()}")

def route_after_check(state: SQLAgentState) -> Literal["run_query", "write_sql", "__end__"]:
    if state.get("error"):
        if state["attempts"] >= MAX_TRIES:
            return END
        return "write_sql"
    return "run_query"


def route_after_run(state: SQLAgentState) -> Literal["write_sql", "__end__"]:
    if state.get("error"):
        if state["attempts"] >= MAX_TRIES:
            return END
        return "write_sql"
    return END

builder = StateGraph(SQLAgentState)

builder.add_node("write_sql", Nodes().write_sql)
builder.add_node("check_query", Nodes().check_query)
builder.add_node("run_query", Nodes().run_query)

builder.add_edge(START, "write_sql")
builder.add_edge("write_sql", "check_query")
builder.add_conditional_edges("check_query", route_after_check)
builder.add_conditional_edges("run_query", route_after_run)

sql_graph = builder.compile()

sql_graph.get_graph().draw_mermaid_png(output_file_path="sql_nodes.png")

while True:
    try:
        print("Chinook SQL Agent ready. Type 'exit' or 'quit' to stop.\n")
        chinook_schema = db.get_table_info()
        question = input("Ask Chinook>: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nExiting.")
        break

    if not question:
        continue
    if question.lower() in {"exit", "quit", "q"}:
        print("Good Bye!")
        break

    result = sql_graph.invoke(
        {
            "question": question,
            "schema": chinook_schema,
            "sql_query": "",
            "query_result": None,
            "error": None,
            "attempts": 0,
        }
    )

    print(f"\nAttempts used: ({result['attempts']} attempt(s)): Generated SQL: {result['sql_query']}")

    if result.get("error"):
        print(f"Failed: {result['error']}")
    else:
        print(f"Result:\n{result['query_result']}")
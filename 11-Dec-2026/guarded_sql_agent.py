from typing import Literal

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

from nodes import Nodes
from state import GuardedSQLState
from state_nodes import StateNodes

class GuardedSQLAgent:
    def __init__(self):
        self.checkpointer = InMemorySaver()
        self.graph = self._build_graph()

    @staticmethod
    def _route_after_check(
        state: GuardedSQLState,
    ) -> Literal[Nodes.RUN_QUERY, Nodes.WRITE_SQL, "__end__"]:
        max_retries = state.get("max_retries", 3)
        if state.get("error"):
            return END if state["attempts"] >= max_retries else Nodes.WRITE_SQL
        return Nodes.RUN_QUERY

    @staticmethod
    def _route_after_run(
        state: GuardedSQLState,
    ) -> Literal[Nodes.WRITE_SQL, "__end__"]:
        max_retries = state.get("max_retries", 3)
        if state.get("approval_status") == "rejected":
            return END
        if state.get("error"):
            return END if state["attempts"] >= max_retries else Nodes.WRITE_SQL
        return END

    def _build_graph(self):
        builder = StateGraph(GuardedSQLState)
        builder.add_node(Nodes.WRITE_SQL, StateNodes().write_sql)
        builder.add_node(Nodes.CHECK_QUERY, StateNodes().check_query)
        builder.add_node(Nodes.RUN_QUERY, StateNodes().run_query)

        builder.add_edge(START, Nodes.WRITE_SQL)
        builder.add_edge(Nodes.WRITE_SQL, Nodes.CHECK_QUERY)
        builder.add_conditional_edges(Nodes.CHECK_QUERY, self._route_after_check)
        builder.add_conditional_edges(Nodes.RUN_QUERY, self._route_after_run)

        builder_graph = builder.compile(checkpointer=self.checkpointer)
        builder_graph.get_graph().draw_mermaid_png(output_file_path="guarded_sql_agent.png")
        return builder_graph

    def ask(
        self,
        question: str,
        thread_id: str = "chinook-session",
        max_retries: int = 3,
    ) -> GuardedSQLState:
        config = {"configurable": {"thread_id": thread_id}}
        state = self.graph.invoke(
            {
                "question": question.strip(),
                "schema": StateNodes().get_schema(),
                "sql_query": "",
                "row_count": None,
                "query_result": None,
                "approval_status": None,
                "error": None,
                "attempts": 0,
                "max_retries": max_retries,
            },
            config=config,
        )

        while "__interrupt__" in state:
            payload = state["__interrupt__"][0].value
            print("\n--- Approval Required ---")
            print(payload["message"])
            print(f"SQL: {payload['sql_query']}")
            ans = input("Approve? [y/N]: ").strip().lower()
            state = self.graph.invoke(
                Command(resume={"approved": ans in {"y", "yes"}}),
                config=config,
            )
        return state

def _print_result(res: GuardedSQLState) -> None:
    print(f"\nSQL ({res['attempts']} attempt(s)): {res['sql_query']}")
    if res.get("error"):
        print(f"Error: {res['error']}\n")
    else:
        print(f"Rows: {res['row_count']}")
        print(f"Result: {res['query_result']}\n")

def main() -> None:
    agent = GuardedSQLAgent()
    print("Guarded SQL Agent ready. Type 'exit' or 'quit' to stop.\n")

    turn = 0
    while True:
        try:
            question = input("Ask Chinook> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if not question:
            continue
        if question.lower() in {"exit", "quit", "q"}:
            break

        turn += 1
        res = agent.ask(question, thread_id=f"chinook-session-{turn}", max_retries=3)
        _print_result(res)


if __name__ == "__main__":
    main()
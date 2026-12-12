import os
import sqlite3

from pathlib import Path
from dotenv import load_dotenv

from langgraph.types import interrupt
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from sql_guardrails import is_write_or_ddl_query, load_sqlite_schema
from state import GuardedSQLState, ROW_APPROVAL_THRESHOLD

load_dotenv()

os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
MODEL_NAME = os.getenv("GROQ_MODEL_NAME")
DB_PATH = os.getenv("CHINOOK_DB_PATH")


class StateNodes:
    def __init__(self):
        BASE_DIR = Path(__file__).resolve().parent
        PROJECT_ROOT = BASE_DIR.parent
        DEFAULT_DB = PROJECT_ROOT / DB_PATH

        self.db_path = DEFAULT_DB
        self.schema = load_sqlite_schema(self.db_path)
        self.llm = ChatGroq(model=MODEL_NAME, temperature=0)

    def get_schema(self):
        return self.schema


    def write_sql(self, state: GuardedSQLState) -> dict:
        attempts = state.get("attempts", 0) + 1
        error = state.get("error")

        system_prompt = (
            "You are a read-only SQLite analyst querying the Chinook database.\n"
            "Output ONLY raw SELECT or WITH SQL with no markdown fences or semicolons.\n"
            "Never generate INSERT, UPDATE, DELETE, DROP, ALTER, or CREATE statements.\n\n"
            f"Database Schema:\n{state['schema']}"
        )

        if error:
            user_prompt = (
                f"Question: {state['question']}\n"
                f"Previous SQL: {state['sql_query']}\n"
                f"Error / Feedback: {error}\n\n"
                "Fix the SQLite query."
            )
        else:
            user_prompt = f"Write a read-only SQLite query for: {state['question']}"

        raw = self.llm.invoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
        ).content.strip()

        sql_query = (
            raw.removeprefix("```sql")
            .removeprefix("```")
            .removesuffix("```")
            .strip()
        )
        return {
            "sql_query": sql_query,
            "attempts": attempts,
            "error": None,
            "approval_status": None,
        }

    def check_query(self, state: GuardedSQLState) -> dict:
        blocked_reason = is_write_or_ddl_query(state["sql_query"])
        if blocked_reason:
            return {"error": blocked_reason}
        return {"error": None}

    def run_query(self, state: GuardedSQLState) -> dict:
        conn = None
        try:
            conn = sqlite3.connect(f"{self.db_path.as_uri()}?mode=ro", uri=True)
            cursor = conn.cursor()
            cursor.execute(state["sql_query"])
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            rows = cursor.fetchall()
            row_count = len(rows)
            formatted = str({"columns": columns, "row_count": row_count, "rows": rows})

            if row_count > ROW_APPROVAL_THRESHOLD:
                decision = interrupt(
                    {
                        "reason": "row_threshold_exceeded",
                        "row_count": row_count,
                        "threshold": ROW_APPROVAL_THRESHOLD,
                        "sql_query": state["sql_query"],
                        "preview_rows": rows[:5],
                        "message": (
                            f"Query returned {row_count} rows "
                            f"(greater than {ROW_APPROVAL_THRESHOLD}). Approve returning rows?"
                        ),
                    }
                )
                approved = (
                    bool(decision)
                    if not isinstance(decision, dict)
                    else bool(decision.get("approved"))
                )
                if not approved:
                    return {
                        "row_count": row_count,
                        "query_result": None,
                        "approval_status": "rejected",
                        "error": f"Human reviewer rejected result set of {row_count} rows.",
                    }
                return {
                    "row_count": row_count,
                    "query_result": formatted,
                    "approval_status": "approved",
                    "error": None,
                }

            return {
                "row_count": row_count,
                "query_result": formatted,
                "approval_status": "not_required",
                "error": None,
            }
        except sqlite3.Error as e:
            return {
                "row_count": None,
                "query_result": None,
                "error": f"Execution Error: {e}",
            }
        finally:
            if conn is not None:
                conn.close()
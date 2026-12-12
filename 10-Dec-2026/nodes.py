import os
from pathlib import Path
from typing import Optional, TypedDict

import sqlite3
from dotenv import load_dotenv

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

load_dotenv()

os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
MODEL_NAME = os.getenv("GROQ_MODEL_NAME")
DB_PATH = os.getenv("CHINOOK_DB_PATH")

#StateGraph
class SQLAgentState(TypedDict):
    question: str
    schema: str
    sql_query: str
    query_result: Optional[str]
    error: Optional[str]
    attempts: int


class Nodes:
    def __init__(self):
        BASE_DIR = Path(__file__).resolve().parent
        PROJECT_ROOT = BASE_DIR.parent
        DEFAULT_DB = PROJECT_ROOT / DB_PATH

        self.db_path = DEFAULT_DB
        self.llm = ChatGroq(model=MODEL_NAME,temperature=0)

    def write_sql(self, state: SQLAgentState) -> dict:
        attempts = state.get("attempts", 0) + 1
        error = state.get("error")

        system_prompt = (
            "You are an expert SQLite developer. Output ONLY raw SQL with no markdown "
            "formatting or backticks.\n"
            f"Database Schema:\n{state['schema']}"
        )

        if error:
            user_prompt = (
                f"Original Question: {state['question']}\n"
                f"Previous Query: {state['sql_query']}\n"
                f"Database/Validation Error: {error}\n\n"
                "Fix the SQL query to resolve the error above."
            )
        else:
            user_prompt = f"Write a SELECT query to answer: {state['question']}"

        response = self.llm.invoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
        )

        # Clean accidental markdown fences if the LLM includes them
        cleaned_sql = (
            response.content.strip().removeprefix("```sql").removesuffix("```").strip()
        )

        return {
            "sql_query": cleaned_sql,
            "attempts": attempts,
            "error": None,
        }


    def check_query(self, state: SQLAgentState) -> dict:
        query = state["sql_query"].strip()
        upper_query = query.upper()

        forbidden = ("DROP ", "DELETE ", "UPDATE ", "INSERT ", "ALTER ", "TRUNCATE ")
        if not upper_query.startswith("SELECT") and not upper_query.startswith("WITH"):
            return {"error": "Only SELECT or WITH (CTE) queries are permitted."}
        if any(keyword in upper_query for keyword in forbidden):
            return {"error": "Destructive SQL keywords are blocked."}

        # LLM Double-Check for subtle syntax/logic issues
        prompt = (
            "Review this SQLite query for syntax errors, invalid column names, or "
            "incorrect joins against the schema. If it is valid, reply with 'VALID'. "
            "Otherwise, briefly explain the error.\n\n"
            f"Schema:\n{state['schema']}\n\nQuery:\n{query}"
        )
        review = self.llm.invoke([HumanMessage(content=prompt)]).content.strip()

        if review != "VALID" and not review.startswith("VALID"):
            return {"error": f"Query Check Failed: {review}"}

        return {"error": None}


    def run_query(self, state: SQLAgentState) -> dict:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(state["sql_query"])
            rows = cursor.fetchall()
            conn.close()

            return {"query_result": str(rows), "error": None}
        except Exception as e:
            return {"error": f"Execution Error: {str(e)}", "query_result": None}

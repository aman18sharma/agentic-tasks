import os
import sqlite3
from dotenv import load_dotenv
from langchain.tools import tool

load_dotenv()

DB_PATH = os.getenv("CHINOOK_DB_PATH")

@tool
def list_tables() -> str:
    """List all tables in the SQLite database."""

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' ORDER BY name"
        )
        tables = [row[0] for row in cursor.fetchall()]

    return ", ".join(tables)


@tool
def get_schema(table_name: str) -> str:
    """Get the column schema of a database table."""

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name=?",
            (table_name,)
        )

        if not cursor.fetchone():
            return f"Table '{table_name}' not found."

        cursor = conn.execute(
            "SELECT sql FROM sqlite_master "
            "WHERE type='table' AND name=?",
            (table_name,)
        )

        return cursor.fetchone()[0]

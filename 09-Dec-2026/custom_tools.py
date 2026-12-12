import os
from pathlib import Path
import sqlite3
from dotenv import load_dotenv
from langchain.tools import tool

load_dotenv()

DB_PATH = os.getenv("CHINOOK_DB_PATH")

def database_path() -> str:
    BASE_DIR = Path(__file__).resolve().parent
    PROJECT_ROOT = BASE_DIR.parent
    DEFAULT_DB = PROJECT_ROOT / DB_PATH

    return DEFAULT_DB

@tool
def list_tables() -> str:
    """List all tables in the SQLite database."""

    with sqlite3.connect(database_path()) as conn:
        cursor = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' ORDER BY name"
        )
        tables = [row[0] for row in cursor.fetchall()]

    return ", ".join(tables)


@tool
def get_schema(table_name: str) -> str:
    """Get the column schema of a database table."""

    with sqlite3.connect(database_path()) as conn:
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

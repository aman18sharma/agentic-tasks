from pathlib import Path
import re
import sqlite3
from typing import Optional

FORBIDDEN_PATTERN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP)\b",
    re.IGNORECASE,
)


def is_write_or_ddl_query(sql: str) -> Optional[str]:
    """Return an error reason if SQL attempts writes, DDL, or non-read statements."""
    cleaned = sql.strip().rstrip(";").strip()
    if not cleaned:
        return "Empty SQL query."

    no_comments = re.sub(r"--[^\n]*", " ", cleaned)
    no_comments = re.sub(r"/\*.*?\*/", " ", no_comments, flags=re.DOTALL).strip()

    match = FORBIDDEN_PATTERN.search(no_comments)
    if match:
        return f"Blocked statement: {match.group(1).upper()} operations are not allowed."

    if not re.match(r"^(SELECT|WITH)\b", no_comments, flags=re.IGNORECASE):
        return "Blocked statement: only read-only SELECT or WITH queries are permitted."

    return None


def load_sqlite_schema(db_path: Path, sample_rows: int = 3) -> str:
    """Extract table DDL and sample rows directly from SQLite."""
    conn = sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True)
    try:
        cursor = conn.cursor()
        tables = [
            row[0]
            for row in cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name;"
            ).fetchall()
        ]

        blocks: list[str] = []
        for table in tables:
            ddl_row = cursor.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' AND name = ?;",
                (table,),
            ).fetchone()
            ddl = ddl_row[0].strip() if ddl_row and ddl_row[0] else ""

            sample = cursor.execute(
                f'SELECT * FROM "{table}" LIMIT ?;', (sample_rows,)
            ).fetchall()
            cols = [desc[0] for desc in cursor.description] if cursor.description else []

            part = [ddl]
            if sample and cols:
                lines = ["\t".join(cols)] + [
                    "\t".join(str(val) for val in r) for r in sample
                ]
                part.append(
                    f"/* {sample_rows} sample rows from {table}:\n"
                    + "\n".join(lines)
                    + "\n*/"
                )
            blocks.append("\n".join(part))

        return "\n\n".join(blocks)
    finally:
        conn.close()
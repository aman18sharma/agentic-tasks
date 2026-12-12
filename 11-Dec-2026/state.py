from typing import Optional, TypedDict

ROW_APPROVAL_THRESHOLD = 1000


class GuardedSQLState(TypedDict):
    question: str
    schema: str
    sql_query: str
    row_count: Optional[int]
    query_result: Optional[str]
    approval_status: Optional[str]
    error: Optional[str]
    attempts: int
    max_retries: int
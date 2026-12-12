from enum import StrEnum

class Nodes(StrEnum):
    WRITE_SQL = "write_sql"
    CHECK_QUERY = "check_query"
    RUN_QUERY = "run_query"
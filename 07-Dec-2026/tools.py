from datetime import datetime, timezone, timedelta
import numexpr
from langchain.tools import tool

@tool
def calculator(expression: str) -> str:
    """Evaluate a mathematical expression and return the result.

    Args:
        expression: A valid math expression using numbers and operators
                    like +, -, *, /, **, (, ), or functions like sqrt().
                    Example: '(348 * 19) + 42'
    """
    try:
        # Safely evaluate numeric expressions without Python's unsafe eval()
        result = numexpr.evaluate(expression.strip()).item()
        return str(result)
    except Exception as e:
        return f"Error evaluating '{expression}': {e}"

@tool
def get_time(utc_offset_hours: int = 5, utc_offset_minutes: int = 30) -> str:
    """Get the current date and time for a given UTC offset.

    Args:
        utc_offset_hours: Hours offset from UTC (e.g., 5 for India, -5 for EST, 0 for UTC).
        utc_offset_minutes: Minutes offset from UTC (e.g., 30 for India, 0 for UTC).
                            Defaults to 5 hours 30 minutes (IST / UTC+5:30).
    """
    try:
        tz = timezone(timedelta(hours=utc_offset_hours, minutes=utc_offset_minutes))
        now = datetime.now(tz)
        return now.strftime("%Y-%m-%d %H:%M:%S %Z (%A)")
    except Exception as e:
        return f"Error getting time: {e}"
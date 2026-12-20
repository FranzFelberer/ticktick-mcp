"""Utility functions for TickTick MCP server (AC-004).

This module contains helper functions for:
- Date formatting and conversion
- Error message formatting
- String matching (Levenshtein distance, fuzzy matching)
"""

from typing import Optional, List, Dict, Any, Literal
from datetime import date, datetime
import requests

# Type alias for match modes
MatchMode = Literal["exact", "partial", "fuzzy"]


def format_date(date_str: Optional[str], include_time: bool = False) -> Optional[str]:
    """Format a TickTick date string to a readable format.

    Args:
        date_str: ISO format date string from TickTick API
        include_time: If True, include time in output for non-midnight times

    Returns:
        Formatted date string or None
    """
    if not date_str:
        return None
    try:
        # Parse ISO format: 2026-02-13T00:00:00.000+0000
        dt = datetime.fromisoformat(
            date_str.replace("+0000", "+00:00").replace(".000", "")
        )
        if include_time and (dt.hour != 0 or dt.minute != 0):
            return dt.strftime("%a %d %b %y %H:%M")
        return dt.strftime("%a %d %b %y")
    except (ValueError, AttributeError):
        return None


def format_date_for_api(date_str: str) -> str:
    """Convert date string to TickTick API format.

    Accepts:
    - YYYY-MM-DD (date only, will add T00:00:00+0000)
    - YYYY-MM-DDTHH:MM:SS (datetime, will add +0000)

    Returns: ISO format string for TickTick API
    """
    if "T" in date_str:
        # Already has time component
        if "+" not in date_str and "-" not in date_str[10:]:
            # No timezone, add UTC
            return f"{date_str}+0000"
        return date_str
    else:
        # Date only, add midnight time
        return f"{date_str}T00:00:00+0000"


def date_to_stamp(date_str: Optional[str] = None) -> int:
    """Convert YYYY-MM-DD to the YYYYMMDD int used by the habit API.

    Without an argument, today's local date is used.

    Raises:
        ValueError: If date_str is not a valid YYYY-MM-DD date.
    """
    if date_str is None:
        day = date.today()
    else:
        day = datetime.strptime(date_str, "%Y-%m-%d").date()
    return int(day.strftime("%Y%m%d"))


def stamp_to_date(stamp: int) -> str:
    """Convert a YYYYMMDD int from the habit API to YYYY-MM-DD."""
    s = str(stamp)
    return f"{s[0:4]}-{s[4:6]}-{s[6:8]}"


def format_api_error(error: Exception) -> str:
    """Format an API error into a user-friendly message with suggestions."""
    if isinstance(error, requests.exceptions.ConnectionError):
        return (
            "Error: Connection failed. Please check your network connection "
            "and try again. If the problem persists, the TickTick service may be temporarily unavailable."
        )
    elif isinstance(error, requests.exceptions.Timeout):
        return (
            "Error: Request timed out. The TickTick server took too long to respond. "
            "Please try again in a few moments."
        )
    elif isinstance(error, requests.exceptions.HTTPError):
        status_code = ""
        if hasattr(error, "response") and error.response is not None:
            status_code = f" (Status: {error.response.status_code})"
        return (
            f"Error: API request failed{status_code}. "
            "Please check that your authentication is valid and try again."
        )
    else:
        return f"Error: An unexpected error occurred: {str(error)}. Please try again."


def levenshtein_distance(s1: str, s2: str) -> int:
    """Calculate the Levenshtein (edit) distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)

    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def find_task_by_title(
    tasks: List[Dict[str, Any]],
    search_title: str,
    match_mode: MatchMode = "partial",
) -> Optional[Dict[str, Any]]:
    """Find a task by title using the specified match mode.

    Args:
        tasks: List of task dictionaries
        search_title: Title to search for
        match_mode: Matching strategy - "exact", "partial", or "fuzzy"

    Returns:
        Matching task dict or None
    """
    search_lower = search_title.lower()

    if match_mode == "exact":
        # Exact match only (case-insensitive)
        return next(
            (t for t in tasks if t["title"].lower() == search_lower),
            None,
        )
    elif match_mode == "partial":
        # First try exact match, then partial (contains)
        task = next(
            (t for t in tasks if t["title"].lower() == search_lower),
            None,
        )
        if not task:
            task = next(
                (t for t in tasks if search_lower in t["title"].lower()),
                None,
            )
        return task
    elif match_mode == "fuzzy":
        # First try exact, then partial, then fuzzy
        task = next(
            (t for t in tasks if t["title"].lower() == search_lower),
            None,
        )
        if task:
            return task

        task = next(
            (t for t in tasks if search_lower in t["title"].lower()),
            None,
        )
        if task:
            return task

        # Fuzzy match using Levenshtein distance
        # Allow up to 30% edit distance relative to search term length
        max_distance = max(2, len(search_title) // 3)
        best_match = None
        best_distance = float("inf")

        for t in tasks:
            distance = levenshtein_distance(search_lower, t["title"].lower())
            if distance <= max_distance and distance < best_distance:
                best_match = t
                best_distance = distance

        return best_match
    else:
        # Default to partial for backward compatibility
        return find_task_by_title(tasks, search_title, "partial")

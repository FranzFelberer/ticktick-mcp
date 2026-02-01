"""Task filtering functions (AC-006).

This module contains filter functions for TickTick tasks:
- filter_by_priority: Filter by priority level (high, medium, low, none)
- filter_by_due_date: Filter by due date (today, tomorrow, this_week, overdue, upcoming)
- filter_by_status: Filter by completion status (active, completed, all)
- apply_filters: Combine multiple filters
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Literal

# Type aliases for filter values
PriorityFilter = Literal["high", "medium", "low", "none"]
DueFilter = Literal["today", "tomorrow", "this_week", "overdue", "upcoming"]
StatusFilter = Literal["active", "completed", "all"]

# Priority value mapping
PRIORITY_MAP = {
    "high": 5,
    "medium": 3,
    "low": 1,
    "none": 0,
}

VALID_PRIORITIES = set(PRIORITY_MAP.keys())
VALID_DUE_FILTERS = {"today", "tomorrow", "this_week", "overdue", "upcoming"}
VALID_STATUS_FILTERS = {"active", "completed", "all"}


def _parse_date(date_str: Optional[str]) -> Optional[datetime]:
    """Parse a date string from TickTick API format.

    Args:
        date_str: Date string in format 'YYYY-MM-DDTHH:MM:SS+ZZZZ' or similar

    Returns:
        datetime object or None if parsing fails
    """
    if not date_str:
        return None

    try:
        # Handle various date formats from TickTick API
        # Format: 2026-01-31T00:00:00+0000
        if "+" in date_str:
            date_part = date_str.split("+")[0]
        elif "-" in date_str and "T" in date_str:
            # Format: 2026-01-31T00:00:00-0500
            parts = date_str.rsplit("-", 1)
            if len(parts[1]) == 4:  # Timezone offset
                date_part = parts[0]
            else:
                date_part = date_str
        else:
            date_part = date_str

        return datetime.fromisoformat(date_part.replace("Z", ""))
    except (ValueError, AttributeError):
        return None


def _get_date_range(due_filter: str) -> tuple[datetime, datetime]:
    """Get date range for a due filter.

    Args:
        due_filter: One of 'today', 'tomorrow', 'this_week', 'overdue', 'upcoming'

    Returns:
        Tuple of (start_date, end_date) for the filter range
    """
    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1) - timedelta(seconds=1)

    if due_filter == "today":
        return (today_start, today_end)
    elif due_filter == "tomorrow":
        tomorrow_start = today_start + timedelta(days=1)
        tomorrow_end = tomorrow_start + timedelta(days=1) - timedelta(seconds=1)
        return (tomorrow_start, tomorrow_end)
    elif due_filter == "this_week":
        week_end = today_start + timedelta(days=7) - timedelta(seconds=1)
        return (today_start, week_end)
    elif due_filter == "overdue":
        # Past dates (before today start)
        far_past = today_start - timedelta(days=365 * 10)
        return (far_past, today_start - timedelta(seconds=1))
    elif due_filter == "upcoming":
        # Future dates (after today end)
        far_future = today_start + timedelta(days=365 * 10)
        return (today_end + timedelta(seconds=1), far_future)
    else:
        raise ValueError(f"Invalid due filter: {due_filter}")


def filter_by_priority(
    tasks: List[Dict[str, Any]], priority: Optional[PriorityFilter]
) -> List[Dict[str, Any]]:
    """Filter tasks by priority level.

    Args:
        tasks: List of task dictionaries
        priority: Priority filter ('high', 'medium', 'low', 'none') or None for all

    Returns:
        Filtered list of tasks

    Raises:
        ValueError: If priority is not a valid filter value
    """
    if priority is None:
        return tasks

    if priority not in VALID_PRIORITIES:
        raise ValueError(f"Invalid priority filter: {priority}. Valid values: {', '.join(VALID_PRIORITIES)}")

    priority_value = PRIORITY_MAP[priority]
    return [t for t in tasks if t.get("priority", 0) == priority_value]


def filter_by_due_date(
    tasks: List[Dict[str, Any]], due: Optional[DueFilter]
) -> List[Dict[str, Any]]:
    """Filter tasks by due date.

    Args:
        tasks: List of task dictionaries
        due: Due filter ('today', 'tomorrow', 'this_week', 'overdue', 'upcoming') or None for all

    Returns:
        Filtered list of tasks

    Raises:
        ValueError: If due is not a valid filter value
    """
    if due is None:
        return tasks

    if due not in VALID_DUE_FILTERS:
        raise ValueError(f"Invalid due filter: {due}. Valid values: {', '.join(VALID_DUE_FILTERS)}")

    start_date, end_date = _get_date_range(due)
    result = []

    for task in tasks:
        due_date = _parse_date(task.get("dueDate"))
        if due_date is None:
            continue  # Skip tasks without due date

        if start_date <= due_date <= end_date:
            result.append(task)

    return result


def filter_by_status(
    tasks: List[Dict[str, Any]], status: Optional[StatusFilter]
) -> List[Dict[str, Any]]:
    """Filter tasks by completion status.

    Args:
        tasks: List of task dictionaries
        status: Status filter ('active', 'completed', 'all') or None for active

    Returns:
        Filtered list of tasks

    Raises:
        ValueError: If status is not a valid filter value
    """
    # Default to active if None
    if status is None:
        status = "active"

    if status not in VALID_STATUS_FILTERS:
        raise ValueError(f"Invalid status filter: {status}. Valid values: {', '.join(VALID_STATUS_FILTERS)}")

    if status == "all":
        return tasks
    elif status == "active":
        return [t for t in tasks if t.get("status", 0) != 2]
    else:  # completed
        return [t for t in tasks if t.get("status", 0) == 2]


def apply_filters(
    tasks: List[Dict[str, Any]],
    priority: Optional[PriorityFilter] = None,
    due: Optional[DueFilter] = None,
    status: Optional[StatusFilter] = None,
) -> List[Dict[str, Any]]:
    """Apply multiple filters to tasks.

    Filters are applied in order: status -> priority -> due date.
    Status defaults to 'active' if not specified.

    Args:
        tasks: List of task dictionaries
        priority: Priority filter or None
        due: Due date filter or None
        status: Status filter or None (defaults to 'active')

    Returns:
        Filtered list of tasks

    Raises:
        ValueError: If any filter value is invalid
    """
    result = tasks

    # Apply status filter first (default: active)
    result = filter_by_status(result, status)

    # Apply priority filter
    if priority is not None:
        result = filter_by_priority(result, priority)

    # Apply due date filter
    if due is not None:
        result = filter_by_due_date(result, due)

    return result

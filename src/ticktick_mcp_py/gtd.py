"""GTD (Getting Things Done) classification functions (AC-006).

This module contains helper functions for GTD-style task classification:
- is_engaged: Check if task needs immediate attention (high priority OR due today/overdue)
- is_next: Check if task is for next work session (medium priority OR due tomorrow)
- is_someday: Check if task has no time pressure (no dates, low/no priority)
- classify_for_weekly_review: Group tasks for weekly review
- get_engaged_tasks: Filter tasks to only engaged ones
- get_next_tasks: Filter tasks to only next ones
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any, NamedTuple, Optional
from ticktick_mcp_py.utils import parse_api_datetime


class WeeklyReviewGroups(NamedTuple):
    """Container for weekly review task groups.

    Attributes:
        overdue: Tasks with due dates in the past
        today: Tasks due today
        this_week: Tasks due within the next 7 days (excluding today)
        no_date: Tasks without any due date
    """

    overdue: List[Dict[str, Any]]
    today: List[Dict[str, Any]]
    this_week: List[Dict[str, Any]]
    no_date: List[Dict[str, Any]]


def _parse_date(date_str: Optional[str]) -> Optional[datetime]:
    """Parse a TickTick date string to naive local time (offset honoured)."""
    return parse_api_datetime(date_str)


def _is_today(date_str: Optional[str]) -> bool:
    """Check if a date is today."""
    if not date_str:
        return False

    parsed = _parse_date(date_str)
    if not parsed:
        return False

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)

    return today <= parsed < tomorrow


def _is_overdue(date_str: Optional[str]) -> bool:
    """Check if a date is in the past (before today)."""
    if not date_str:
        return False

    parsed = _parse_date(date_str)
    if not parsed:
        return False

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    return parsed < today


def _is_tomorrow(date_str: Optional[str]) -> bool:
    """Check if a date is tomorrow."""
    if not date_str:
        return False

    parsed = _parse_date(date_str)
    if not parsed:
        return False

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    day_after = tomorrow + timedelta(days=1)

    return tomorrow <= parsed < day_after


def _is_this_week(date_str: Optional[str]) -> bool:
    """Check if a date is within the next 7 days (excluding today and tomorrow)."""
    if not date_str:
        return False

    parsed = _parse_date(date_str)
    if not parsed:
        return False

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    day_after_tomorrow = today + timedelta(days=2)
    week_end = today + timedelta(days=7)

    return day_after_tomorrow <= parsed < week_end


def _is_completed(task: Dict[str, Any]) -> bool:
    """Check if a task is completed (status == 2)."""
    return task.get("status", 0) == 2


def is_engaged(task: Dict[str, Any]) -> bool:
    """Check if a task is engaged (needs immediate attention).

    A task is engaged if:
    - It has high priority (5), OR
    - It is due today, OR
    - It is overdue

    Completed tasks are never engaged.

    Args:
        task: Task dictionary from TickTick API

    Returns:
        True if task is engaged, False otherwise
    """
    if _is_completed(task):
        return False

    # High priority is engaged
    if task.get("priority", 0) == 5:
        return True

    due_date = task.get("dueDate")

    # Due today is engaged
    if _is_today(due_date):
        return True

    # Overdue is engaged
    if _is_overdue(due_date):
        return True

    return False


def is_next(task: Dict[str, Any]) -> bool:
    """Check if a task is next (for next work session).

    A task is next if:
    - It has medium priority (3), OR
    - It is due tomorrow

    A task is NOT next if it's already engaged (high priority, due today, or overdue).
    Completed tasks are never next.

    Args:
        task: Task dictionary from TickTick API

    Returns:
        True if task is next, False otherwise
    """
    if _is_completed(task):
        return False

    # If it's engaged, it's not "next"
    if is_engaged(task):
        return False

    # Medium priority is next
    if task.get("priority", 0) == 3:
        return True

    due_date = task.get("dueDate")

    # Due tomorrow is next
    if _is_tomorrow(due_date):
        return True

    return False


def is_someday(task: Dict[str, Any]) -> bool:
    """Check if a task is someday (no time pressure).

    A task is someday if:
    - It has no start date AND no due date
    - It is not high priority (engaged) or medium priority (next)

    Completed tasks are never someday.

    Args:
        task: Task dictionary from TickTick API

    Returns:
        True if task is someday, False otherwise
    """
    if _is_completed(task):
        return False

    # Has any date? Not someday
    if task.get("dueDate") or task.get("startDate"):
        return False

    # High or medium priority tasks have implicit urgency
    priority = task.get("priority", 0)
    if priority >= 3:  # Medium (3) or High (5)
        return False

    return True


def classify_for_weekly_review(tasks: List[Dict[str, Any]]) -> WeeklyReviewGroups:
    """Classify tasks into groups for weekly review.

    Groups:
    - Overdue: Tasks with due dates in the past
    - Today: Tasks due today
    - This Week: Tasks due within the next 7 days (excluding today)
    - No Date: Tasks without any due date

    Completed tasks are excluded from all groups.

    Args:
        tasks: List of task dictionaries

    Returns:
        WeeklyReviewGroups containing the classified tasks
    """
    overdue: List[Dict[str, Any]] = []
    today: List[Dict[str, Any]] = []
    this_week: List[Dict[str, Any]] = []
    no_date: List[Dict[str, Any]] = []

    for task in tasks:
        if _is_completed(task):
            continue

        due_date = task.get("dueDate")

        if not due_date:
            no_date.append(task)
        elif _is_overdue(due_date):
            overdue.append(task)
        elif _is_today(due_date):
            today.append(task)
        elif _is_tomorrow(due_date) or _is_this_week(due_date):
            this_week.append(task)
        # Tasks beyond this week are not included in weekly review

    return WeeklyReviewGroups(
        overdue=overdue,
        today=today,
        this_week=this_week,
        no_date=no_date,
    )


def get_engaged_tasks(tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Filter tasks to only engaged ones.

    Args:
        tasks: List of task dictionaries

    Returns:
        List of engaged tasks
    """
    return [t for t in tasks if is_engaged(t)]


def get_next_tasks(tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Filter tasks to only next ones.

    Args:
        tasks: List of task dictionaries

    Returns:
        List of next tasks
    """
    return [t for t in tasks if is_next(t)]

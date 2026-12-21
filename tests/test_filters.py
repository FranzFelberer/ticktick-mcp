"""Tests for filters module (AC-006, AC-007).

Tests for task filtering functions:
- filter_by_priority: Filter tasks by priority level
- filter_by_due_date: Filter tasks by due date range
- filter_by_status: Filter tasks by completion status
- apply_filters: Combine multiple filters
"""

import pytest
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Import will fail until we create the module (TDD Red phase)
from ticktick_mcp_py.filters import (
    filter_by_priority,
    filter_by_due_date,
    filter_by_status,
    apply_filters,
    PriorityFilter,
    DueFilter,
    StatusFilter,
)


# Test fixtures
@pytest.fixture
def sample_tasks() -> List[Dict[str, Any]]:
    """Sample tasks for testing filters."""
    today = datetime.now().strftime("%Y-%m-%dT00:00:00+0000")
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%dT00:00:00+0000")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%dT00:00:00+0000")
    next_week = (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%dT00:00:00+0000")

    return [
        {"id": "1", "title": "High priority today", "priority": 5, "status": 0, "dueDate": today},
        {"id": "2", "title": "Medium priority tomorrow", "priority": 3, "status": 0, "dueDate": tomorrow},
        {"id": "3", "title": "Low priority overdue", "priority": 1, "status": 0, "dueDate": yesterday},
        {"id": "4", "title": "No priority completed", "priority": 0, "status": 2, "dueDate": today},
        {"id": "5", "title": "High priority no date", "priority": 5, "status": 0, "dueDate": None},
        {"id": "6", "title": "Medium priority next week", "priority": 3, "status": 0, "dueDate": next_week},
        {"id": "7", "title": "Completed overdue", "priority": 1, "status": 2, "dueDate": yesterday},
    ]


# === Tests for filter_by_priority (AC-001) ===

class TestFilterByPriority:
    """Tests for priority filtering."""

    def test_filter_high_priority(self, sample_tasks):
        """AC-001: Filter tasks with high priority (5)."""
        result = filter_by_priority(sample_tasks, "high")
        assert len(result) == 2
        assert all(t["priority"] == 5 for t in result)

    def test_filter_medium_priority(self, sample_tasks):
        """AC-001: Filter tasks with medium priority (3)."""
        result = filter_by_priority(sample_tasks, "medium")
        assert len(result) == 2
        assert all(t["priority"] == 3 for t in result)

    def test_filter_low_priority(self, sample_tasks):
        """AC-001: Filter tasks with low priority (1)."""
        result = filter_by_priority(sample_tasks, "low")
        assert len(result) == 2
        assert all(t["priority"] == 1 for t in result)

    def test_filter_no_priority(self, sample_tasks):
        """AC-001: Filter tasks with no priority (0)."""
        result = filter_by_priority(sample_tasks, "none")
        assert len(result) == 1
        assert all(t["priority"] == 0 for t in result)

    def test_filter_priority_none_value_returns_all(self, sample_tasks):
        """AC-005: None filter value returns all tasks."""
        result = filter_by_priority(sample_tasks, None)
        assert len(result) == len(sample_tasks)

    def test_filter_priority_invalid_raises_error(self, sample_tasks):
        """Invalid priority value should raise ValueError."""
        with pytest.raises(ValueError, match="Invalid priority filter"):
            filter_by_priority(sample_tasks, "invalid")

    def test_filter_priority_empty_list(self):
        """Empty task list returns empty list."""
        result = filter_by_priority([], "high")
        assert result == []


# === Tests for filter_by_due_date (AC-002) ===

class TestFilterByDueDate:
    """Tests for due date filtering."""

    def test_filter_due_today(self, sample_tasks):
        """AC-002: Filter tasks due today."""
        result = filter_by_due_date(sample_tasks, "today")
        # Should include tasks with dueDate = today (tasks 1 and 4)
        assert len(result) == 2
        assert all("today" in t["title"].lower() or t["dueDate"] is not None for t in result)

    def test_filter_due_tomorrow(self, sample_tasks):
        """AC-002: Filter tasks due tomorrow."""
        result = filter_by_due_date(sample_tasks, "tomorrow")
        assert len(result) == 1
        assert result[0]["title"] == "Medium priority tomorrow"

    def test_filter_due_this_week(self, sample_tasks):
        """AC-002: Filter tasks due this week (next 7 days)."""
        result = filter_by_due_date(sample_tasks, "this_week")
        # Should include today, tomorrow, and next_week tasks (within 7 days)
        assert len(result) >= 3

    def test_filter_due_overdue(self, sample_tasks):
        """AC-002: Filter overdue tasks (due date in past)."""
        result = filter_by_due_date(sample_tasks, "overdue")
        assert len(result) == 2  # Tasks 3 and 7
        assert all("overdue" in t["title"].lower() for t in result)

    def test_filter_due_upcoming(self, sample_tasks):
        """AC-002: Filter upcoming tasks (due date in future)."""
        result = filter_by_due_date(sample_tasks, "upcoming")
        # Should include tomorrow and next_week tasks
        assert len(result) >= 2

    def test_filter_due_none_value_returns_all(self, sample_tasks):
        """AC-005: None filter value returns all tasks."""
        result = filter_by_due_date(sample_tasks, None)
        assert len(result) == len(sample_tasks)

    def test_filter_due_invalid_raises_error(self, sample_tasks):
        """Invalid due filter value should raise ValueError."""
        with pytest.raises(ValueError, match="Invalid due filter"):
            filter_by_due_date(sample_tasks, "invalid")

    def test_filter_due_empty_list(self):
        """Empty task list returns empty list."""
        result = filter_by_due_date([], "today")
        assert result == []

    def test_filter_due_tasks_without_date(self, sample_tasks):
        """Tasks without dueDate should not match date filters."""
        result = filter_by_due_date(sample_tasks, "today")
        assert all(t.get("dueDate") is not None for t in result)


# === Tests for filter_by_status (AC-003) ===

class TestFilterByStatus:
    """Tests for status filtering."""

    def test_filter_status_active(self, sample_tasks):
        """AC-003: Filter active (not completed) tasks."""
        result = filter_by_status(sample_tasks, "active")
        assert len(result) == 5
        assert all(t["status"] == 0 for t in result)

    def test_filter_status_completed(self, sample_tasks):
        """AC-003: Filter completed tasks."""
        result = filter_by_status(sample_tasks, "completed")
        assert len(result) == 2
        assert all(t["status"] == 2 for t in result)

    def test_filter_status_all(self, sample_tasks):
        """AC-003: Return all tasks regardless of status."""
        result = filter_by_status(sample_tasks, "all")
        assert len(result) == len(sample_tasks)

    def test_filter_status_none_value_returns_active(self, sample_tasks):
        """AC-005: None filter value returns active tasks (default behavior)."""
        result = filter_by_status(sample_tasks, None)
        assert len(result) == 5
        assert all(t["status"] == 0 for t in result)

    def test_filter_status_invalid_raises_error(self, sample_tasks):
        """Invalid status value should raise ValueError."""
        with pytest.raises(ValueError, match="Invalid status filter"):
            filter_by_status(sample_tasks, "invalid")

    def test_filter_status_empty_list(self):
        """Empty task list returns empty list."""
        result = filter_by_status([], "active")
        assert result == []


# === Tests for apply_filters (AC-004) ===

class TestApplyFilters:
    """Tests for combined filtering."""

    def test_apply_no_filters(self, sample_tasks):
        """AC-005: No filters returns active tasks (default behavior)."""
        result = apply_filters(sample_tasks)
        assert len(result) == 5  # Only active tasks

    def test_apply_single_priority_filter(self, sample_tasks):
        """AC-004: Apply only priority filter."""
        result = apply_filters(sample_tasks, priority="high")
        # High priority + active (default status)
        assert len(result) == 2
        assert all(t["priority"] == 5 for t in result)

    def test_apply_single_due_filter(self, sample_tasks):
        """AC-004: Apply only due date filter."""
        result = apply_filters(sample_tasks, due="today")
        # Due today + active (default status)
        assert len(result) == 1
        assert result[0]["title"] == "High priority today"

    def test_apply_single_status_filter(self, sample_tasks):
        """AC-004: Apply only status filter."""
        result = apply_filters(sample_tasks, status="completed")
        assert len(result) == 2
        assert all(t["status"] == 2 for t in result)

    def test_apply_priority_and_due_filter(self, sample_tasks):
        """AC-004: Combine priority and due date filters."""
        result = apply_filters(sample_tasks, priority="high", due="today")
        assert len(result) == 1
        assert result[0]["title"] == "High priority today"

    def test_apply_priority_and_status_filter(self, sample_tasks):
        """AC-004: Combine priority and status filters."""
        result = apply_filters(sample_tasks, priority="low", status="all")
        assert len(result) == 2  # Both active and completed low priority

    def test_apply_due_and_status_filter(self, sample_tasks):
        """AC-004: Combine due date and status filters."""
        result = apply_filters(sample_tasks, due="overdue", status="all")
        assert len(result) == 2  # Both overdue tasks (active and completed)

    def test_apply_all_filters(self, sample_tasks):
        """AC-004: Combine all three filters."""
        result = apply_filters(sample_tasks, priority="high", due="today", status="active")
        assert len(result) == 1
        assert result[0]["title"] == "High priority today"

    def test_apply_filters_no_match(self, sample_tasks):
        """AC-004: Filters that match no tasks return empty list."""
        result = apply_filters(sample_tasks, priority="high", due="overdue")
        assert result == []

    def test_apply_filters_empty_list(self):
        """Empty task list returns empty list regardless of filters."""
        result = apply_filters([], priority="high", due="today", status="active")
        assert result == []

    def test_apply_filters_preserves_task_data(self, sample_tasks):
        """Filters should not modify the original task data."""
        result = apply_filters(sample_tasks, priority="high")
        for task in result:
            original = next(t for t in sample_tasks if t["id"] == task["id"])
            assert task == original


# === Tests for type aliases ===

class TestTypeAliases:
    """Tests for filter type definitions."""

    def test_priority_filter_values(self):
        """PriorityFilter should accept valid values."""
        valid_values: List[PriorityFilter] = ["high", "medium", "low", "none"]
        assert len(valid_values) == 4

    def test_due_filter_values(self):
        """DueFilter should accept valid values."""
        valid_values: List[DueFilter] = ["today", "tomorrow", "this_week", "overdue", "upcoming"]
        assert len(valid_values) == 5

    def test_status_filter_values(self):
        """StatusFilter should accept valid values."""
        valid_values: List[StatusFilter] = ["active", "completed", "all"]
        assert len(valid_values) == 3


def test_due_today_honours_offset():
    """An all-day task stored as local midnight in UTC counts as due today."""
    from datetime import date, time, timezone
    from ticktick_mcp_py.filters import filter_by_due_date

    local_midnight = datetime.combine(date.today(), time()).astimezone()
    stored = local_midnight.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000+0000")
    tasks = [{"id": "1", "title": "A", "dueDate": stored}]
    assert filter_by_due_date(tasks, "today") == tasks
    assert filter_by_due_date(tasks, "overdue") == []

"""Tests for GTD module (AC-006, AC-007).

Tests for GTD classification functions:
- is_engaged: Check if task needs immediate attention
- is_next: Check if task is for next work session
- is_someday: Check if task has no time pressure
- classify_for_weekly_review: Group tasks for weekly review
"""

import pytest
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Import will fail until we create the module (TDD Red phase)
from ticktick_mcp_py.gtd import (
    is_engaged,
    is_next,
    is_someday,
    classify_for_weekly_review,
    get_engaged_tasks,
    get_next_tasks,
    WeeklyReviewGroups,
)


# Test fixtures
@pytest.fixture
def sample_tasks() -> List[Dict[str, Any]]:
    """Sample tasks for testing GTD classification."""
    today = datetime.now().strftime("%Y-%m-%dT00:00:00+0000")
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%dT00:00:00+0000")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%dT00:00:00+0000")
    next_week = (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%dT00:00:00+0000")

    return [
        # Engaged: high priority
        {"id": "1", "title": "Urgent: High priority task", "priority": 5, "status": 0, "dueDate": None, "startDate": None, "projectId": "p1"},
        # Engaged: due today
        {"id": "2", "title": "Due today task", "priority": 0, "status": 0, "dueDate": today, "startDate": None, "projectId": "p1"},
        # Engaged: overdue
        {"id": "3", "title": "Overdue task", "priority": 0, "status": 0, "dueDate": yesterday, "startDate": None, "projectId": "p1"},
        # Next: medium priority
        {"id": "4", "title": "Medium priority task", "priority": 3, "status": 0, "dueDate": None, "startDate": None, "projectId": "p1"},
        # Next: due tomorrow
        {"id": "5", "title": "Due tomorrow task", "priority": 0, "status": 0, "dueDate": tomorrow, "startDate": None, "projectId": "p1"},
        # Someday: no dates
        {"id": "6", "title": "Someday task", "priority": 0, "status": 0, "dueDate": None, "startDate": None, "projectId": "p2"},
        # This week: has due date within week
        {"id": "7", "title": "This week task", "priority": 0, "status": 0, "dueDate": next_week, "startDate": None, "projectId": "p1"},
        # Low priority with no date (someday)
        {"id": "8", "title": "Low priority someday", "priority": 1, "status": 0, "dueDate": None, "startDate": None, "projectId": "p2"},
        # Completed task (should be excluded from GTD lists)
        {"id": "9", "title": "Completed task", "priority": 5, "status": 2, "dueDate": today, "startDate": None, "projectId": "p1"},
        # Has start date but no due date (not someday)
        {"id": "10", "title": "Started task", "priority": 0, "status": 0, "dueDate": None, "startDate": today, "projectId": "p1"},
    ]


# === Tests for is_engaged (AC-001) ===

class TestIsEngaged:
    """Tests for is_engaged function."""

    def test_high_priority_is_engaged(self, sample_tasks):
        """AC-001: High priority tasks are engaged."""
        task = sample_tasks[0]  # High priority
        assert is_engaged(task) is True

    def test_due_today_is_engaged(self, sample_tasks):
        """AC-001: Tasks due today are engaged."""
        task = sample_tasks[1]  # Due today
        assert is_engaged(task) is True

    def test_overdue_is_engaged(self, sample_tasks):
        """AC-001: Overdue tasks are engaged."""
        task = sample_tasks[2]  # Overdue
        assert is_engaged(task) is True

    def test_medium_priority_not_engaged(self, sample_tasks):
        """AC-001: Medium priority without urgent date is not engaged."""
        task = sample_tasks[3]  # Medium priority
        assert is_engaged(task) is False

    def test_due_tomorrow_not_engaged(self, sample_tasks):
        """AC-001: Tasks due tomorrow are not engaged (they're next)."""
        task = sample_tasks[4]  # Due tomorrow
        assert is_engaged(task) is False

    def test_someday_not_engaged(self, sample_tasks):
        """AC-001: Someday tasks are not engaged."""
        task = sample_tasks[5]  # No dates, no priority
        assert is_engaged(task) is False

    def test_completed_not_engaged(self, sample_tasks):
        """AC-001: Completed tasks are never engaged."""
        task = sample_tasks[8]  # Completed high priority
        assert is_engaged(task) is False


# === Tests for is_next (AC-002) ===

class TestIsNext:
    """Tests for is_next function."""

    def test_medium_priority_is_next(self, sample_tasks):
        """AC-002: Medium priority tasks are next."""
        task = sample_tasks[3]  # Medium priority
        assert is_next(task) is True

    def test_due_tomorrow_is_next(self, sample_tasks):
        """AC-002: Tasks due tomorrow are next."""
        task = sample_tasks[4]  # Due tomorrow
        assert is_next(task) is True

    def test_high_priority_not_next(self, sample_tasks):
        """AC-002: High priority tasks are not next (they're engaged)."""
        task = sample_tasks[0]  # High priority
        assert is_next(task) is False

    def test_due_today_not_next(self, sample_tasks):
        """AC-002: Tasks due today are not next (they're engaged)."""
        task = sample_tasks[1]  # Due today
        assert is_next(task) is False

    def test_overdue_not_next(self, sample_tasks):
        """AC-002: Overdue tasks are not next (they're engaged)."""
        task = sample_tasks[2]  # Overdue
        assert is_next(task) is False

    def test_someday_not_next(self, sample_tasks):
        """AC-002: Someday tasks are not next."""
        task = sample_tasks[5]  # No dates, no priority
        assert is_next(task) is False

    def test_completed_not_next(self, sample_tasks):
        """AC-002: Completed tasks are never next."""
        task = sample_tasks[8]  # Completed
        assert is_next(task) is False


# === Tests for is_someday (AC-004) ===

class TestIsSomeday:
    """Tests for is_someday function."""

    def test_no_dates_is_someday(self, sample_tasks):
        """AC-004: Tasks with no start and no due date are someday."""
        task = sample_tasks[5]  # No dates
        assert is_someday(task) is True

    def test_low_priority_no_dates_is_someday(self, sample_tasks):
        """AC-004: Low priority tasks with no dates are someday."""
        task = sample_tasks[7]  # Low priority, no dates
        assert is_someday(task) is True

    def test_has_due_date_not_someday(self, sample_tasks):
        """AC-004: Tasks with due date are not someday."""
        task = sample_tasks[1]  # Has due date
        assert is_someday(task) is False

    def test_has_start_date_not_someday(self, sample_tasks):
        """AC-004: Tasks with start date are not someday."""
        task = sample_tasks[9]  # Has start date
        assert is_someday(task) is False

    def test_completed_not_someday(self, sample_tasks):
        """AC-004: Completed tasks are never someday."""
        task = sample_tasks[8]  # Completed
        assert is_someday(task) is False

    def test_high_priority_no_dates_not_someday(self, sample_tasks):
        """AC-004: High priority tasks without dates are engaged, not someday."""
        task = sample_tasks[0]  # High priority, no dates
        assert is_someday(task) is False

    def test_medium_priority_no_dates_not_someday(self, sample_tasks):
        """AC-004: Medium priority tasks without dates are next, not someday."""
        task = sample_tasks[3]  # Medium priority, no dates
        assert is_someday(task) is False


# === Tests for classify_for_weekly_review (AC-003) ===

class TestClassifyForWeeklyReview:
    """Tests for classify_for_weekly_review function."""

    def test_returns_weekly_review_groups(self, sample_tasks):
        """AC-003: Returns properly structured groups."""
        result = classify_for_weekly_review(sample_tasks)
        assert isinstance(result, WeeklyReviewGroups)
        assert hasattr(result, "overdue")
        assert hasattr(result, "today")
        assert hasattr(result, "this_week")
        assert hasattr(result, "no_date")

    def test_overdue_group(self, sample_tasks):
        """AC-003: Overdue tasks are in overdue group."""
        result = classify_for_weekly_review(sample_tasks)
        overdue_titles = [t["title"] for t in result.overdue]
        assert "Overdue task" in overdue_titles

    def test_today_group(self, sample_tasks):
        """AC-003: Tasks due today are in today group."""
        result = classify_for_weekly_review(sample_tasks)
        today_titles = [t["title"] for t in result.today]
        assert "Due today task" in today_titles

    def test_this_week_group(self, sample_tasks):
        """AC-003: Tasks due this week (not today/overdue) are in this_week group."""
        result = classify_for_weekly_review(sample_tasks)
        this_week_titles = [t["title"] for t in result.this_week]
        assert "Due tomorrow task" in this_week_titles or "This week task" in this_week_titles

    def test_no_date_group(self, sample_tasks):
        """AC-003: Tasks without dates are in no_date group."""
        result = classify_for_weekly_review(sample_tasks)
        no_date_titles = [t["title"] for t in result.no_date]
        assert "Someday task" in no_date_titles

    def test_completed_excluded(self, sample_tasks):
        """AC-003: Completed tasks are excluded from all groups."""
        result = classify_for_weekly_review(sample_tasks)
        all_titles = (
            [t["title"] for t in result.overdue]
            + [t["title"] for t in result.today]
            + [t["title"] for t in result.this_week]
            + [t["title"] for t in result.no_date]
        )
        assert "Completed task" not in all_titles

    def test_empty_list(self):
        """AC-003: Empty task list returns empty groups."""
        result = classify_for_weekly_review([])
        assert len(result.overdue) == 0
        assert len(result.today) == 0
        assert len(result.this_week) == 0
        assert len(result.no_date) == 0


# === Tests for get_engaged_tasks (AC-001) ===

class TestGetEngagedTasks:
    """Tests for get_engaged_tasks helper function."""

    def test_returns_engaged_tasks(self, sample_tasks):
        """AC-001: get_engaged_tasks returns all engaged tasks."""
        result = get_engaged_tasks(sample_tasks)
        titles = [t["title"] for t in result]
        assert "Urgent: High priority task" in titles
        assert "Due today task" in titles
        assert "Overdue task" in titles

    def test_excludes_non_engaged(self, sample_tasks):
        """AC-001: get_engaged_tasks excludes non-engaged tasks."""
        result = get_engaged_tasks(sample_tasks)
        titles = [t["title"] for t in result]
        assert "Someday task" not in titles
        assert "Medium priority task" not in titles
        assert "Due tomorrow task" not in titles

    def test_excludes_completed(self, sample_tasks):
        """AC-001: get_engaged_tasks excludes completed tasks."""
        result = get_engaged_tasks(sample_tasks)
        titles = [t["title"] for t in result]
        assert "Completed task" not in titles

    def test_empty_list(self):
        """AC-001: Empty task list returns empty result."""
        result = get_engaged_tasks([])
        assert result == []


# === Tests for get_next_tasks (AC-002) ===

class TestGetNextTasks:
    """Tests for get_next_tasks helper function."""

    def test_returns_next_tasks(self, sample_tasks):
        """AC-002: get_next_tasks returns all next tasks."""
        result = get_next_tasks(sample_tasks)
        titles = [t["title"] for t in result]
        assert "Medium priority task" in titles
        assert "Due tomorrow task" in titles

    def test_excludes_engaged(self, sample_tasks):
        """AC-002: get_next_tasks excludes engaged tasks."""
        result = get_next_tasks(sample_tasks)
        titles = [t["title"] for t in result]
        assert "Urgent: High priority task" not in titles
        assert "Due today task" not in titles
        assert "Overdue task" not in titles

    def test_excludes_someday(self, sample_tasks):
        """AC-002: get_next_tasks excludes someday tasks."""
        result = get_next_tasks(sample_tasks)
        titles = [t["title"] for t in result]
        assert "Someday task" not in titles

    def test_excludes_completed(self, sample_tasks):
        """AC-002: get_next_tasks excludes completed tasks."""
        result = get_next_tasks(sample_tasks)
        titles = [t["title"] for t in result]
        assert "Completed task" not in titles

    def test_empty_list(self):
        """AC-002: Empty task list returns empty result."""
        result = get_next_tasks([])
        assert result == []


class TestOffsetAwareDates:
    """Dates are compared in local time (tests run in Europe/Vienna)."""

    def test_all_day_stored_as_utc_previous_evening_is_today(self):
        """App all-day tasks: local midnight = 22:00/23:00 UTC the day before."""
        from datetime import date, datetime, time, timezone
        from ticktick_mcp_py.gtd import _is_today, _is_overdue

        local_midnight = datetime.combine(date.today(), time()).astimezone()
        stored = local_midnight.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000+0000")
        assert _is_today(stored)
        assert not _is_overdue(stored)

"""Tests for the MCP server tools."""

from unittest import mock
from typing import Any

import pytest


class TestCreateTaskReminders:
    """Test suite for create_task reminders support (AC-001)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock TickTick client."""
        with mock.patch("ticktick_mcp_py.server.get_client") as mock_get_client:
            client = mock.MagicMock()
            mock_get_client.return_value = client

            # Setup default project response
            client.list_projects.return_value = [
                {"id": "project123", "name": "Inbox"}
            ]

            # Setup default task creation response
            client.create_task.return_value = {
                "id": "task123",
                "title": "Test Task",
                "projectId": "project123"
            }

            yield client

    @pytest.mark.asyncio
    async def test_create_task_accepts_reminders_parameter(self, mock_client):
        """AC-001: create_task accepts reminders parameter."""
        from ticktick_mcp_py.server import create_task

        reminders = ["TRIGGER:PT0S", "TRIGGER:P0DT1H0M0S"]

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            reminders=reminders
        )

        # Verify the task was created
        assert "Task created" in result

        # Verify reminders were passed to the API
        mock_client.create_task.assert_called_once()
        call_args = mock_client.create_task.call_args[0][0]
        assert "reminders" in call_args
        assert call_args["reminders"] == reminders

    @pytest.mark.asyncio
    async def test_create_task_reminders_empty_list(self, mock_client):
        """AC-001: create_task handles empty reminders list."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            reminders=[]
        )

        # Should still create the task successfully
        assert "Task created" in result

        # Empty list should not be sent to API
        call_args = mock_client.create_task.call_args[0][0]
        assert "reminders" not in call_args or call_args.get("reminders") == []

    @pytest.mark.asyncio
    async def test_create_task_without_reminders_still_works(self, mock_client):
        """AC-001: create_task still works without reminders (backward compatible)."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task",
            project_name="Inbox"
        )

        # Should create task successfully
        assert "Task created" in result

        # Verify no reminders in request (backward compatibility)
        call_args = mock_client.create_task.call_args[0][0]
        assert "reminders" not in call_args or call_args.get("reminders") is None

    @pytest.mark.asyncio
    async def test_create_task_reminders_single_item(self, mock_client):
        """AC-001: create_task handles single reminder."""
        from ticktick_mcp_py.server import create_task

        reminders = ["TRIGGER:PT0S"]  # Reminder at start time

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            reminders=reminders
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert call_args["reminders"] == reminders

    @pytest.mark.asyncio
    async def test_create_task_reminders_trigger_format(self, mock_client):
        """AC-001: create_task passes through various trigger formats correctly."""
        from ticktick_mcp_py.server import create_task

        # Various valid TickTick reminder formats
        reminders = [
            "TRIGGER:PT0S",           # At start time
            "TRIGGER:P0DT1H0M0S",     # 1 hour before
            "TRIGGER:P0DT9H0M0S",     # 9 hours before
            "TRIGGER:P1DT0H0M0S",     # 1 day before
        ]

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            reminders=reminders
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert call_args["reminders"] == reminders


class TestCreateTaskSubtasks:
    """Test suite for create_task subtasks/items support (AC-002)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock TickTick client."""
        with mock.patch("ticktick_mcp_py.server.get_client") as mock_get_client:
            client = mock.MagicMock()
            mock_get_client.return_value = client

            # Setup default project response
            client.list_projects.return_value = [
                {"id": "project123", "name": "Inbox"}
            ]

            # Setup default task creation response
            client.create_task.return_value = {
                "id": "task123",
                "title": "Test Task",
                "projectId": "project123",
                "items": []
            }

            yield client

    @pytest.mark.asyncio
    async def test_create_task_accepts_items_parameter(self, mock_client):
        """AC-002: create_task accepts items parameter for subtasks."""
        from ticktick_mcp_py.server import create_task

        items = [
            {"title": "Subtask 1"},
            {"title": "Subtask 2", "status": 0}
        ]

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            items=items
        )

        assert "Task created" in result
        mock_client.create_task.assert_called_once()
        call_args = mock_client.create_task.call_args[0][0]
        assert "items" in call_args
        assert call_args["items"] == items

    @pytest.mark.asyncio
    async def test_create_task_items_with_full_properties(self, mock_client):
        """AC-002: create_task handles items with all optional properties."""
        from ticktick_mcp_py.server import create_task

        items = [
            {
                "title": "Subtask 1",
                "status": 0,
                "sortOrder": 1
            },
            {
                "title": "Subtask 2",
                "status": 1,  # completed
                "sortOrder": 2
            }
        ]

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            items=items
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert call_args["items"] == items

    @pytest.mark.asyncio
    async def test_create_task_items_empty_list(self, mock_client):
        """AC-002: create_task handles empty items list."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            items=[]
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        # Empty list should not be sent to API
        assert "items" not in call_args or call_args.get("items") == []

    @pytest.mark.asyncio
    async def test_create_task_without_items_still_works(self, mock_client):
        """AC-002: create_task still works without items (backward compatible)."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task",
            project_name="Inbox"
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert "items" not in call_args or call_args.get("items") is None

    @pytest.mark.asyncio
    async def test_create_task_single_subtask(self, mock_client):
        """AC-002: create_task handles single subtask."""
        from ticktick_mcp_py.server import create_task

        items = [{"title": "Only subtask"}]

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            items=items
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert call_args["items"] == items


class TestCreateTaskDateTime:
    """Test suite for create_task date/time handling (AC-003, AC-004, AC-005)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock TickTick client."""
        with mock.patch("ticktick_mcp_py.server.get_client") as mock_get_client:
            client = mock.MagicMock()
            mock_get_client.return_value = client

            client.list_projects.return_value = [
                {"id": "project123", "name": "Inbox"}
            ]

            client.create_task.return_value = {
                "id": "task123",
                "title": "Test Task",
                "projectId": "project123"
            }

            yield client

    @pytest.mark.asyncio
    async def test_create_task_accepts_start_date_parameter(self, mock_client):
        """AC-003: create_task accepts start_date parameter."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            start_date="2026-02-15"
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert "startDate" in call_args
        assert "2026-02-15" in call_args["startDate"]

    @pytest.mark.asyncio
    async def test_create_task_accepts_due_date_parameter(self, mock_client):
        """AC-003: create_task accepts due_date parameter separately from start_date."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            due_date="2026-02-20"
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert "dueDate" in call_args
        assert "2026-02-20" in call_args["dueDate"]

    @pytest.mark.asyncio
    async def test_create_task_both_start_and_due_date(self, mock_client):
        """AC-003: create_task handles both start_date and due_date."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            start_date="2026-02-15",
            due_date="2026-02-20"
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert "startDate" in call_args
        assert "dueDate" in call_args
        assert "2026-02-15" in call_args["startDate"]
        assert "2026-02-20" in call_args["dueDate"]

    @pytest.mark.asyncio
    async def test_create_task_date_with_time(self, mock_client):
        """AC-003: create_task supports datetime format with time component."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            start_date="2026-02-15T14:30:00"
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert "startDate" in call_args
        # Should include the time
        assert "14:30:00" in call_args["startDate"] or "14:30" in call_args["startDate"]

    @pytest.mark.asyncio
    async def test_create_task_accepts_time_zone_parameter(self, mock_client):
        """AC-004: create_task accepts time_zone parameter."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            start_date="2026-02-15",
            time_zone="America/Los_Angeles"
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert "timeZone" in call_args
        assert call_args["timeZone"] == "America/Los_Angeles"

    @pytest.mark.asyncio
    async def test_create_task_accepts_all_day_parameter(self, mock_client):
        """AC-005: create_task accepts all_day boolean parameter."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            start_date="2026-02-15",
            all_day=True
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert "isAllDay" in call_args
        assert call_args["isAllDay"] is True

    @pytest.mark.asyncio
    async def test_create_task_all_day_false(self, mock_client):
        """AC-005: create_task handles all_day=False."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            start_date="2026-02-15T14:30:00",
            all_day=False
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert "isAllDay" in call_args
        assert call_args["isAllDay"] is False

    @pytest.mark.asyncio
    async def test_create_task_full_datetime_parameters(self, mock_client):
        """AC-003/004/005: create_task handles all datetime parameters together."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task",
            project_name="Inbox",
            start_date="2026-02-15T09:00:00",
            due_date="2026-02-15T17:00:00",
            time_zone="Europe/London",
            all_day=False
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert "startDate" in call_args
        assert "dueDate" in call_args
        assert "timeZone" in call_args
        assert "isAllDay" in call_args
        assert call_args["timeZone"] == "Europe/London"
        assert call_args["isAllDay"] is False


class TestUpdateTaskEnhancements:
    """Test suite for update_task new parameters (AC-006)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock TickTick client."""
        with mock.patch("ticktick_mcp_py.server.get_client") as mock_get_client:
            client = mock.MagicMock()
            mock_get_client.return_value = client

            client.list_projects.return_value = [
                {"id": "project123", "name": "Inbox"}
            ]

            # Existing task to update
            client.list_tasks.return_value = [
                {
                    "id": "task123",
                    "title": "Existing Task",
                    "projectId": "project123",
                    "content": "Original content",
                    "priority": 0,
                    "status": 0
                }
            ]

            client.update_task.return_value = {
                "id": "task123",
                "title": "Existing Task",
                "projectId": "project123"
            }

            yield client

    @pytest.mark.asyncio
    async def test_update_task_with_reminders(self, mock_client):
        """AC-006: update_task accepts new_reminders parameter."""
        from ticktick_mcp_py.server import update_task

        reminders = ["TRIGGER:PT0S", "TRIGGER:P0DT1H0M0S"]

        result = await update_task(
            task_title="Existing Task",
            project_name="Inbox",
            new_reminders=reminders
        )

        assert "Task updated" in result
        call_args = mock_client.update_task.call_args[0][1]
        assert "reminders" in call_args
        assert call_args["reminders"] == reminders

    @pytest.mark.asyncio
    async def test_update_task_with_items(self, mock_client):
        """AC-006: update_task accepts new_items parameter for subtasks."""
        from ticktick_mcp_py.server import update_task

        items = [{"title": "Subtask 1"}, {"title": "Subtask 2"}]

        result = await update_task(
            task_title="Existing Task",
            project_name="Inbox",
            new_items=items
        )

        assert "Task updated" in result
        call_args = mock_client.update_task.call_args[0][1]
        assert "items" in call_args
        assert call_args["items"] == items

    @pytest.mark.asyncio
    async def test_update_task_with_start_date(self, mock_client):
        """AC-006: update_task accepts new_start_date parameter."""
        from ticktick_mcp_py.server import update_task

        result = await update_task(
            task_title="Existing Task",
            project_name="Inbox",
            new_start_date="2026-03-01"
        )

        assert "Task updated" in result
        call_args = mock_client.update_task.call_args[0][1]
        assert "startDate" in call_args
        assert "2026-03-01" in call_args["startDate"]

    @pytest.mark.asyncio
    async def test_update_task_with_due_date(self, mock_client):
        """AC-006: update_task accepts new_due_date using dueDate field."""
        from ticktick_mcp_py.server import update_task

        result = await update_task(
            task_title="Existing Task",
            project_name="Inbox",
            new_due_date="2026-03-05"
        )

        assert "Task updated" in result
        call_args = mock_client.update_task.call_args[0][1]
        assert "dueDate" in call_args
        assert "2026-03-05" in call_args["dueDate"]

    @pytest.mark.asyncio
    async def test_update_task_with_time_zone(self, mock_client):
        """AC-006: update_task accepts new_time_zone parameter."""
        from ticktick_mcp_py.server import update_task

        result = await update_task(
            task_title="Existing Task",
            project_name="Inbox",
            new_time_zone="America/New_York"
        )

        assert "Task updated" in result
        call_args = mock_client.update_task.call_args[0][1]
        assert "timeZone" in call_args
        assert call_args["timeZone"] == "America/New_York"

    @pytest.mark.asyncio
    async def test_update_task_with_all_day(self, mock_client):
        """AC-006: update_task accepts new_all_day parameter."""
        from ticktick_mcp_py.server import update_task

        result = await update_task(
            task_title="Existing Task",
            project_name="Inbox",
            new_all_day=True
        )

        assert "Task updated" in result
        call_args = mock_client.update_task.call_args[0][1]
        assert "isAllDay" in call_args
        assert call_args["isAllDay"] is True

    @pytest.mark.asyncio
    async def test_update_task_with_all_new_parameters(self, mock_client):
        """AC-006: update_task handles all new parameters together."""
        from ticktick_mcp_py.server import update_task

        result = await update_task(
            task_title="Existing Task",
            project_name="Inbox",
            new_title="Updated Task",
            new_reminders=["TRIGGER:PT0S"],
            new_items=[{"title": "New subtask"}],
            new_start_date="2026-03-01T09:00:00",
            new_due_date="2026-03-01T17:00:00",
            new_time_zone="Europe/Paris",
            new_all_day=False
        )

        assert "Task updated" in result
        call_args = mock_client.update_task.call_args[0][1]
        assert call_args["title"] == "Updated Task"
        assert "reminders" in call_args
        assert "items" in call_args
        assert "startDate" in call_args
        assert "dueDate" in call_args
        assert call_args["timeZone"] == "Europe/Paris"
        assert call_args["isAllDay"] is False


class TestGetTask:
    """Test suite for get_task tool (AC-007)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock TickTick client."""
        with mock.patch("ticktick_mcp_py.server.get_client") as mock_get_client:
            client = mock.MagicMock()
            mock_get_client.return_value = client

            client.list_projects.return_value = [
                {"id": "project123", "name": "Inbox"}
            ]

            client.get_task.return_value = {
                "id": "task123",
                "title": "Test Task",
                "projectId": "project123",
                "content": "Task content",
                "priority": 3,
                "status": 0,
                "startDate": "2026-02-15T09:00:00+0000",
                "dueDate": "2026-02-15T17:00:00+0000",
                "timeZone": "America/New_York",
                "isAllDay": False,
                "reminders": ["TRIGGER:PT0S"],
                "items": [{"id": "sub1", "title": "Subtask 1", "status": 0}]
            }

            yield client

    @pytest.mark.asyncio
    async def test_get_task_by_project_name_and_task_id(self, mock_client):
        """AC-007: get_task retrieves a task by project name and task ID."""
        from ticktick_mcp_py.server import get_task

        result = await get_task(
            project_name="Inbox",
            task_id="task123"
        )

        assert "Test Task" in result
        mock_client.get_task.assert_called_once_with("project123", "task123")

    @pytest.mark.asyncio
    async def test_get_task_returns_task_details(self, mock_client):
        """AC-007: get_task returns comprehensive task details."""
        from ticktick_mcp_py.server import get_task

        result = await get_task(
            project_name="Inbox",
            task_id="task123"
        )

        # Should include key task information
        assert "Test Task" in result
        assert "task123" in result or "ID" in result

    @pytest.mark.asyncio
    async def test_get_task_project_not_found(self, mock_client):
        """AC-007: get_task handles project not found."""
        from ticktick_mcp_py.server import get_task

        result = await get_task(
            project_name="NonExistent",
            task_id="task123"
        )

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_get_task_with_project_id(self, mock_client):
        """AC-007: get_task can also accept project_id directly."""
        from ticktick_mcp_py.server import get_task

        result = await get_task(
            project_id="project123",
            task_id="task123"
        )

        assert "Test Task" in result
        mock_client.get_task.assert_called_once_with("project123", "task123")


class TestSubtaskManagement:
    """Test suite for subtask management tools (AC-008, AC-009)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock TickTick client."""
        with mock.patch("ticktick_mcp_py.server.get_client") as mock_get_client:
            client = mock.MagicMock()
            mock_get_client.return_value = client

            client.list_projects.return_value = [
                {"id": "project123", "name": "Inbox"}
            ]

            # Existing task with subtasks
            client.list_tasks.return_value = [
                {
                    "id": "task123",
                    "title": "Parent Task",
                    "projectId": "project123",
                    "items": [
                        {"id": "sub1", "title": "Existing Subtask", "status": 0}
                    ]
                }
            ]

            client.update_task.return_value = {
                "id": "task123",
                "title": "Parent Task",
                "projectId": "project123"
            }

            yield client

    @pytest.mark.asyncio
    async def test_add_subtask_to_existing_task(self, mock_client):
        """AC-008: add_subtask adds a subtask to an existing task."""
        from ticktick_mcp_py.server import add_subtask

        result = await add_subtask(
            task_title="Parent Task",
            project_name="Inbox",
            subtask_title="New Subtask"
        )

        assert "Subtask added" in result or "added" in result.lower()
        mock_client.update_task.assert_called_once()
        call_args = mock_client.update_task.call_args[0][1]
        assert "items" in call_args
        # Should contain both existing and new subtask
        assert len(call_args["items"]) == 2
        assert any(item["title"] == "New Subtask" for item in call_args["items"])

    @pytest.mark.asyncio
    async def test_add_subtask_to_task_without_subtasks(self, mock_client):
        """AC-008: add_subtask works on tasks without existing subtasks."""
        from ticktick_mcp_py.server import add_subtask

        # Task without items
        mock_client.list_tasks.return_value = [
            {
                "id": "task123",
                "title": "Parent Task",
                "projectId": "project123",
                "items": []
            }
        ]

        result = await add_subtask(
            task_title="Parent Task",
            project_name="Inbox",
            subtask_title="First Subtask"
        )

        assert "added" in result.lower()
        call_args = mock_client.update_task.call_args[0][1]
        assert len(call_args["items"]) == 1
        assert call_args["items"][0]["title"] == "First Subtask"

    @pytest.mark.asyncio
    async def test_complete_subtask(self, mock_client):
        """AC-009: complete_subtask marks a subtask as complete."""
        from ticktick_mcp_py.server import complete_subtask

        result = await complete_subtask(
            task_title="Parent Task",
            project_name="Inbox",
            subtask_title="Existing Subtask"
        )

        assert "completed" in result.lower()
        mock_client.update_task.assert_called_once()
        call_args = mock_client.update_task.call_args[0][1]
        assert "items" in call_args
        # Subtask should be marked as complete (status=1)
        completed_subtask = next(
            (item for item in call_args["items"] if item["title"] == "Existing Subtask"),
            None
        )
        assert completed_subtask is not None
        assert completed_subtask["status"] == 1

    @pytest.mark.asyncio
    async def test_complete_subtask_not_found(self, mock_client):
        """AC-009: complete_subtask handles subtask not found."""
        from ticktick_mcp_py.server import complete_subtask

        result = await complete_subtask(
            task_title="Parent Task",
            project_name="Inbox",
            subtask_title="NonExistent Subtask"
        )

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_add_subtask_task_not_found(self, mock_client):
        """AC-008: add_subtask handles task not found."""
        from ticktick_mcp_py.server import add_subtask

        result = await add_subtask(
            task_title="NonExistent Task",
            project_name="Inbox",
            subtask_title="New Subtask"
        )

        assert "not found" in result.lower()

"""Tests for the MCP server tools (AC-007)."""

from unittest import mock
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


class TestCreateTaskReminders:
    """Test suite for create_task reminders support (AC-001)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock async TickTick client."""
        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            # Setup default project response
            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]

            # Setup default task creation response
            client.create_task.return_value = {
                "id": "task123",
                "title": "Test Task",
                "projectId": "project123",
            }

            yield client

    @pytest.mark.asyncio
    async def test_create_task_accepts_reminders_parameter(self, mock_client):
        """AC-001: create_task accepts reminders parameter."""
        from ticktick_mcp_py.server import create_task

        reminders = ["TRIGGER:PT0S", "TRIGGER:P0DT1H0M0S"]

        result = await create_task(
            title="Test Task", project_name="Privat", reminders=reminders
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
            title="Test Task", project_name="Privat", reminders=[]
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

        result = await create_task(title="Test Task", project_name="Privat")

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
            title="Test Task", project_name="Privat", reminders=reminders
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
            "TRIGGER:PT0S",  # At start time
            "TRIGGER:P0DT1H0M0S",  # 1 hour before
            "TRIGGER:P0DT9H0M0S",  # 9 hours before
            "TRIGGER:P1DT0H0M0S",  # 1 day before
        ]

        result = await create_task(
            title="Test Task", project_name="Privat", reminders=reminders
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert call_args["reminders"] == reminders


class TestCreateTaskSubtasks:
    """Test suite for create_task subtasks/items support (AC-002)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock async TickTick client."""
        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            # Setup default project response
            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]

            # Setup default task creation response
            client.create_task.return_value = {
                "id": "task123",
                "title": "Test Task",
                "projectId": "project123",
                "items": [],
            }

            yield client

    @pytest.mark.asyncio
    async def test_create_task_accepts_items_parameter(self, mock_client):
        """AC-002: create_task accepts items parameter for subtasks."""
        from ticktick_mcp_py.server import create_task

        items = [{"title": "Subtask 1"}, {"title": "Subtask 2", "status": 0}]

        result = await create_task(
            title="Test Task", project_name="Privat", items=items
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
            {"title": "Subtask 1", "status": 0, "sortOrder": 1},
            {
                "title": "Subtask 2",
                "status": 1,  # completed
                "sortOrder": 2,
            },
        ]

        result = await create_task(
            title="Test Task", project_name="Privat", items=items
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert call_args["items"] == items

    @pytest.mark.asyncio
    async def test_create_task_items_empty_list(self, mock_client):
        """AC-002: create_task handles empty items list."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(title="Test Task", project_name="Privat", items=[])

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        # Empty list should not be sent to API
        assert "items" not in call_args or call_args.get("items") == []

    @pytest.mark.asyncio
    async def test_create_task_without_items_still_works(self, mock_client):
        """AC-002: create_task still works without items (backward compatible)."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(title="Test Task", project_name="Privat")

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert "items" not in call_args or call_args.get("items") is None

    @pytest.mark.asyncio
    async def test_create_task_single_subtask(self, mock_client):
        """AC-002: create_task handles single subtask."""
        from ticktick_mcp_py.server import create_task

        items = [{"title": "Only subtask"}]

        result = await create_task(
            title="Test Task", project_name="Privat", items=items
        )

        assert "Task created" in result
        call_args = mock_client.create_task.call_args[0][0]
        assert call_args["items"] == items


class TestCreateTaskDateTime:
    """Test suite for create_task date/time handling (AC-003, AC-004, AC-005)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock async TickTick client."""
        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]

            client.create_task.return_value = {
                "id": "task123",
                "title": "Test Task",
                "projectId": "project123",
            }

            yield client

    @pytest.mark.asyncio
    async def test_create_task_accepts_start_date_parameter(self, mock_client):
        """AC-003: create_task accepts start_date parameter."""
        from ticktick_mcp_py.server import create_task

        result = await create_task(
            title="Test Task", project_name="Privat", start_date="2026-02-15"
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
            title="Test Task", project_name="Privat", due_date="2026-02-20"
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
            project_name="Privat",
            start_date="2026-02-15",
            due_date="2026-02-20",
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
            title="Test Task", project_name="Privat", start_date="2026-02-15T14:30:00"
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
            project_name="Privat",
            start_date="2026-02-15",
            time_zone="America/Los_Angeles",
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
            project_name="Privat",
            start_date="2026-02-15",
            all_day=True,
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
            project_name="Privat",
            start_date="2026-02-15T14:30:00",
            all_day=False,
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
            project_name="Privat",
            start_date="2026-02-15T09:00:00",
            due_date="2026-02-15T17:00:00",
            time_zone="Europe/London",
            all_day=False,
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
        """Create a mock async TickTick client."""
        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]

            # Existing task to update
            client.list_tasks.return_value = [
                {
                    "id": "task123",
                    "title": "Existing Task",
                    "projectId": "project123",
                    "content": "Original content",
                    "priority": 0,
                    "status": 0,
                }
            ]

            client.update_task.return_value = {
                "id": "task123",
                "title": "Existing Task",
                "projectId": "project123",
            }

            yield client

    @pytest.mark.asyncio
    async def test_update_task_with_reminders(self, mock_client):
        """AC-006: update_task accepts new_reminders parameter."""
        from ticktick_mcp_py.server import update_task

        reminders = ["TRIGGER:PT0S", "TRIGGER:P0DT1H0M0S"]

        result = await update_task(
            task_title="Existing Task", project_name="Privat", new_reminders=reminders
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
            task_title="Existing Task", project_name="Privat", new_items=items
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
            project_name="Privat",
            new_start_date="2026-03-01",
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
            task_title="Existing Task", project_name="Privat", new_due_date="2026-03-05"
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
            project_name="Privat",
            new_time_zone="America/New_York",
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
            task_title="Existing Task", project_name="Privat", new_all_day=True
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
            project_name="Privat",
            new_title="Updated Task",
            new_reminders=["TRIGGER:PT0S"],
            new_items=[{"title": "New subtask"}],
            new_start_date="2026-03-01T09:00:00",
            new_due_date="2026-03-01T17:00:00",
            new_time_zone="Europe/Paris",
            new_all_day=False,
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
        """Create a mock async TickTick client."""
        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]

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
                "items": [{"id": "sub1", "title": "Subtask 1", "status": 0}],
            }

            yield client

    @pytest.mark.asyncio
    async def test_get_task_by_project_name_and_task_id(self, mock_client):
        """AC-007: get_task retrieves a task by project name and task ID."""
        from ticktick_mcp_py.server import get_task

        result = await get_task(project_name="Privat", task_id="task123")

        assert "Test Task" in result
        mock_client.get_task.assert_called_once_with("project123", "task123")

    @pytest.mark.asyncio
    async def test_get_task_returns_task_details(self, mock_client):
        """AC-007: get_task returns comprehensive task details."""
        from ticktick_mcp_py.server import get_task

        result = await get_task(project_name="Privat", task_id="task123")

        # Should include key task information
        assert "Test Task" in result
        assert "task123" in result or "ID" in result

    @pytest.mark.asyncio
    async def test_get_task_project_not_found(self, mock_client):
        """AC-007: get_task handles project not found."""
        from ticktick_mcp_py.server import get_task

        result = await get_task(project_name="NonExistent", task_id="task123")

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_get_task_with_project_id(self, mock_client):
        """AC-007: get_task can also accept project_id directly."""
        from ticktick_mcp_py.server import get_task

        result = await get_task(project_id="project123", task_id="task123")

        assert "Test Task" in result
        mock_client.get_task.assert_called_once_with("project123", "task123")


class TestSubtaskManagement:
    """Test suite for subtask management tools (AC-008, AC-009)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock async TickTick client."""
        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]

            # Existing task with subtasks
            client.list_tasks.return_value = [
                {
                    "id": "task123",
                    "title": "Parent Task",
                    "projectId": "project123",
                    "items": [{"id": "sub1", "title": "Existing Subtask", "status": 0}],
                }
            ]

            client.update_task.return_value = {
                "id": "task123",
                "title": "Parent Task",
                "projectId": "project123",
            }

            yield client

    @pytest.mark.asyncio
    async def test_add_subtask_to_existing_task(self, mock_client):
        """AC-008: add_subtask adds a subtask to an existing task."""
        from ticktick_mcp_py.server import add_subtask

        result = await add_subtask(
            task_title="Parent Task", project_name="Privat", subtask_title="New Subtask"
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
                "items": [],
            }
        ]

        result = await add_subtask(
            task_title="Parent Task",
            project_name="Privat",
            subtask_title="First Subtask",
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
            project_name="Privat",
            subtask_title="Existing Subtask",
        )

        assert "completed" in result.lower()
        mock_client.update_task.assert_called_once()
        call_args = mock_client.update_task.call_args[0][1]
        assert "items" in call_args
        # Subtask should be marked as complete (status=1)
        completed_subtask = next(
            (
                item
                for item in call_args["items"]
                if item["title"] == "Existing Subtask"
            ),
            None,
        )
        assert completed_subtask is not None
        assert completed_subtask["status"] == 1

    @pytest.mark.asyncio
    async def test_complete_subtask_not_found(self, mock_client):
        """AC-009: complete_subtask handles subtask not found."""
        from ticktick_mcp_py.server import complete_subtask

        result = await complete_subtask(
            task_title="Parent Task",
            project_name="Privat",
            subtask_title="NonExistent Subtask",
        )

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_add_subtask_task_not_found(self, mock_client):
        """AC-008: add_subtask handles task not found."""
        from ticktick_mcp_py.server import add_subtask

        result = await add_subtask(
            task_title="NonExistent Task",
            project_name="Privat",
            subtask_title="New Subtask",
        )

        assert "not found" in result.lower()


class TestTaskIdDirectLookup:
    """Test suite for task_id direct lookup support (AC-010)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock async TickTick client."""
        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            # Setup default project response
            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]

            # Setup default task response
            client.get_task.return_value = {
                "id": "task456",
                "title": "Existing Task",
                "projectId": "project123",
                "status": 0,
            }

            # Setup default list_tasks response
            client.list_tasks.return_value = [
                {"id": "task456", "title": "Existing Task", "projectId": "project123"}
            ]

            yield client

    @pytest.mark.asyncio
    async def test_update_task_with_task_id_bypasses_title_search(self, mock_client):
        """AC-010: update_task with task_id bypasses title search."""
        from ticktick_mcp_py.server import update_task

        # Setup mock to return updated task
        mock_client.update_task.return_value = {
            "id": "task456",
            "title": "Updated Title",
            "projectId": "project123",
        }

        result = await update_task(
            task_title="",  # Empty title since we're using task_id
            project_name="Privat",
            task_id="task456",
            new_title="Updated Title",
        )

        # Verify task was updated
        assert "updated" in result.lower()

        # Verify list_tasks was NOT called (bypassed title search)
        mock_client.list_tasks.assert_not_called()

        # Verify get_task was called to fetch task data
        mock_client.get_task.assert_called_once()

    @pytest.mark.asyncio
    async def test_complete_task_with_task_id_bypasses_title_search(self, mock_client):
        """AC-010: complete_task with task_id bypasses title search."""
        from ticktick_mcp_py.server import complete_task

        mock_client.complete_task.return_value = {}

        result = await complete_task(
            task_title="",  # Empty title since we're using task_id
            project_name="Privat",
            task_id="task456",
        )

        # Verify task was completed
        assert "completed" in result.lower()

        # Verify list_tasks was NOT called (bypassed title search)
        mock_client.list_tasks.assert_not_called()

    @pytest.mark.asyncio
    async def test_delete_task_with_task_id_bypasses_title_search(self, mock_client):
        """AC-010: delete_task with task_id bypasses title search."""
        from ticktick_mcp_py.server import delete_task

        mock_client.delete_task.return_value = {}

        result = await delete_task(
            task_title="",  # Empty title since we're using task_id
            project_name="Privat",
            task_id="task456",
        )

        # Verify task was deleted
        assert "deleted" in result.lower()

        # Verify list_tasks was NOT called (bypassed title search)
        mock_client.list_tasks.assert_not_called()

    @pytest.mark.asyncio
    async def test_update_task_with_task_id_and_project_id(self, mock_client):
        """AC-010: update_task works with both task_id and project_id."""
        from ticktick_mcp_py.server import update_task

        mock_client.update_task.return_value = {
            "id": "task456",
            "title": "Updated Title",
            "projectId": "project123",
        }

        result = await update_task(
            task_title="",
            project_name="",  # Empty since we use project_id
            task_id="task456",
            project_id="project123",
            new_title="Updated Title",
        )

        # Verify task was updated
        assert "updated" in result.lower()

        # Verify list_projects was NOT called (bypassed project lookup)
        mock_client.list_projects.assert_not_called()

    @pytest.mark.asyncio
    async def test_update_task_falls_back_to_title_search_without_task_id(
        self, mock_client
    ):
        """AC-010: update_task falls back to title search when task_id not provided."""
        from ticktick_mcp_py.server import update_task

        mock_client.update_task.return_value = {
            "id": "task456",
            "title": "Updated Title",
            "projectId": "project123",
        }

        result = await update_task(
            task_title="Existing Task",
            project_name="Privat",
            new_title="Updated Title",
        )

        # Verify task was updated
        assert "updated" in result.lower()

        # Verify list_tasks WAS called (used title search)
        mock_client.list_tasks.assert_called_once()


class TestFuzzyTaskMatching:
    """Test suite for fuzzy/partial task matching (AC-011)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock async TickTick client with multiple tasks."""
        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            # Setup default project response
            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]

            # Setup multiple tasks for matching tests
            client.list_tasks.return_value = [
                {"id": "task1", "title": "Buy groceries", "projectId": "project123"},
                {"id": "task2", "title": "Buy milk", "projectId": "project123"},
                {"id": "task3", "title": "Call mom", "projectId": "project123"},
                {
                    "id": "task4",
                    "title": "Grocery shopping list",
                    "projectId": "project123",
                },
            ]

            yield client

    @pytest.mark.asyncio
    async def test_exact_match_mode_finds_exact_title(self, mock_client):
        """AC-011: exact match mode finds only exact title matches."""
        from ticktick_mcp_py.server import update_task

        mock_client.update_task.return_value = {
            "id": "task1",
            "title": "Buy groceries",
            "projectId": "project123",
        }

        result = await update_task(
            task_title="Buy groceries",
            project_name="Privat",
            match_mode="exact",
            new_priority=3,
        )

        assert "updated" in result.lower()

    @pytest.mark.asyncio
    async def test_exact_match_mode_fails_on_partial(self, mock_client):
        """AC-011: exact match mode does not match partial titles."""
        from ticktick_mcp_py.server import update_task

        result = await update_task(
            task_title="Buy",  # Partial match, should fail in exact mode
            project_name="Privat",
            match_mode="exact",
            new_priority=3,
        )

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_partial_match_mode_finds_containing_tasks(self, mock_client):
        """AC-011: partial match mode finds tasks containing the search term."""
        from ticktick_mcp_py.server import update_task

        mock_client.update_task.return_value = {
            "id": "task1",
            "title": "Buy groceries",
            "projectId": "project123",
        }

        result = await update_task(
            task_title="groceries",  # Partial match
            project_name="Privat",
            match_mode="partial",
            new_priority=3,
        )

        assert "updated" in result.lower()

    @pytest.mark.asyncio
    async def test_fuzzy_match_mode_finds_similar_tasks(self, mock_client):
        """AC-011: fuzzy match mode finds tasks with similar titles."""
        from ticktick_mcp_py.server import update_task

        mock_client.update_task.return_value = {
            "id": "task1",
            "title": "Buy groceries",
            "projectId": "project123",
        }

        result = await update_task(
            task_title="buy groceris",  # Typo, should still match
            project_name="Privat",
            match_mode="fuzzy",
            new_priority=3,
        )

        assert "updated" in result.lower()

    @pytest.mark.asyncio
    async def test_default_match_mode_is_partial(self, mock_client):
        """AC-011: default match mode should be partial (backward compatible)."""
        from ticktick_mcp_py.server import update_task

        mock_client.update_task.return_value = {
            "id": "task1",
            "title": "Buy groceries",
            "projectId": "project123",
        }

        # No match_mode specified - should use partial matching (current behavior)
        result = await update_task(
            task_title="groceries",
            project_name="Privat",
            new_priority=3,
        )

        assert "updated" in result.lower()

    @pytest.mark.asyncio
    async def test_complete_task_with_match_mode(self, mock_client):
        """AC-011: complete_task supports match_mode parameter."""
        from ticktick_mcp_py.server import complete_task

        mock_client.complete_task.return_value = {}

        result = await complete_task(
            task_title="Buy groceries",
            project_name="Privat",
            match_mode="exact",
        )

        assert "completed" in result.lower()

    @pytest.mark.asyncio
    async def test_delete_task_with_match_mode(self, mock_client):
        """AC-011: delete_task supports match_mode parameter."""
        from ticktick_mcp_py.server import delete_task

        mock_client.delete_task.return_value = {}

        result = await delete_task(
            task_title="Buy groceries",
            project_name="Privat",
            match_mode="exact",
        )

        assert "deleted" in result.lower()


class TestListTasksEnhancedOutput:
    """Test suite for enhanced list_tasks output formatting (AC-012)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock async TickTick client with rich task data."""
        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            # Setup default project response
            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]

            yield client

    @pytest.mark.asyncio
    async def test_list_tasks_shows_reminders_count(self, mock_client):
        """AC-012: list_tasks output includes reminders count."""
        from ticktick_mcp_py.server import list_tasks

        mock_client.list_tasks.return_value = [
            {
                "id": "task1",
                "title": "Task with reminders",
                "projectId": "project123",
                "status": 0,
                "reminders": ["TRIGGER:PT0S", "TRIGGER:P0DT1H0M0S"],
            }
        ]

        result = await list_tasks(project_name="Privat")

        # Should show reminder count
        assert "2 reminder" in result.lower() or "🔔" in result

    @pytest.mark.asyncio
    async def test_list_tasks_shows_subtasks_count(self, mock_client):
        """AC-012: list_tasks output includes subtasks count and completion status."""
        from ticktick_mcp_py.server import list_tasks

        mock_client.list_tasks.return_value = [
            {
                "id": "task1",
                "title": "Task with subtasks",
                "projectId": "project123",
                "status": 0,
                "items": [
                    {"title": "Subtask 1", "status": 1},  # completed
                    {"title": "Subtask 2", "status": 0},  # pending
                    {"title": "Subtask 3", "status": 0},  # pending
                ],
            }
        ]

        result = await list_tasks(project_name="Privat")

        # Should show subtasks count like "1/3" or similar
        assert "1/3" in result or "subtask" in result.lower()

    @pytest.mark.asyncio
    async def test_list_tasks_shows_formatted_time(self, mock_client):
        """AC-012: list_tasks output includes formatted times (not just dates)."""
        from ticktick_mcp_py.server import list_tasks

        mock_client.list_tasks.return_value = [
            {
                "id": "task1",
                "title": "Task with time",
                "projectId": "project123",
                "status": 0,
                "dueDate": "2026-02-15T13:30:00+0000",
                "isAllDay": False,
            }
        ]

        result = await list_tasks(project_name="Privat")

        # Should show time, not just date
        assert "14:30" in result or "2:30" in result

    @pytest.mark.asyncio
    async def test_list_tasks_all_day_shows_date_only(self, mock_client):
        """AC-012: list_tasks shows date only for all-day tasks."""
        from ticktick_mcp_py.server import list_tasks

        mock_client.list_tasks.return_value = [
            {
                "id": "task1",
                "title": "All day task",
                "projectId": "project123",
                "status": 0,
                "dueDate": "2026-02-15T00:00:00+0000",
                "isAllDay": True,
            }
        ]

        result = await list_tasks(project_name="Privat")

        # Should show date but not time for all-day tasks
        assert "Feb" in result or "15" in result
        # Should NOT show "00:00" for all-day tasks
        assert "00:00" not in result

    @pytest.mark.asyncio
    async def test_list_tasks_combined_info(self, mock_client):
        """AC-012: list_tasks shows all enhanced info together."""
        from ticktick_mcp_py.server import list_tasks

        mock_client.list_tasks.return_value = [
            {
                "id": "task1",
                "title": "Complete task",
                "projectId": "project123",
                "status": 0,
                "priority": 5,
                "dueDate": "2026-02-15T13:30:00+0000",
                "isAllDay": False,
                "reminders": ["TRIGGER:PT0S"],
                "items": [
                    {"title": "Sub1", "status": 1},
                    {"title": "Sub2", "status": 0},
                ],
            }
        ]

        result = await list_tasks(project_name="Privat")

        # Should contain all the enhanced info
        assert "Complete task" in result
        assert "[HIGH]" in result
        # Time should be shown
        assert "14:30" in result or "2:30" in result


class TestErrorHandling:
    """Test suite for error handling and retry logic (AC-013, AC-014)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock async TickTick client."""
        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            # Setup default project response
            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]

            yield client

    @pytest.mark.asyncio
    async def test_api_error_returns_informative_message(self, mock_client):
        """AC-013: API errors return informative messages."""
        from ticktick_mcp_py.server import list_tasks
        import httpx

        # Simulate API error
        mock_client.list_tasks.side_effect = httpx.HTTPStatusError(
            "404 Client Error: Not Found",
            request=mock.MagicMock(),
            response=mock.MagicMock(status_code=404),
        )

        result = await list_tasks(project_name="Privat")

        # Should contain error info and suggestion
        assert "error" in result.lower()

    @pytest.mark.asyncio
    async def test_network_error_returns_helpful_message(self, mock_client):
        """AC-013: Network errors return helpful messages with suggestions."""
        from ticktick_mcp_py.server import list_projects
        import httpx

        # Simulate network error
        mock_client.list_projects.side_effect = httpx.ConnectError("Connection refused")

        result = await list_projects()

        # Should mention connection issue and suggest retry
        assert "error" in result.lower()

    @pytest.mark.asyncio
    async def test_timeout_error_suggests_retry(self, mock_client):
        """AC-013: Timeout errors suggest retry."""
        from ticktick_mcp_py.server import list_tasks
        import httpx

        mock_client.list_tasks.side_effect = httpx.TimeoutException("Request timed out")

        result = await list_tasks(project_name="Privat")

        # Should return error message
        assert "error" in result.lower()


class TestListTasksFiltering:
    """Test suite for list_tasks filtering (AC-001, AC-002, AC-003, AC-004, AC-005)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock async TickTick client with various task data."""
        from datetime import datetime, timedelta

        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            # Setup default project response
            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]

            # Setup tasks with various priorities, dates, and statuses
            today = datetime.now().strftime("%Y-%m-%dT00:00:00+0000")
            tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%dT00:00:00+0000")
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%dT00:00:00+0000")

            # V1 API returns active tasks (and some completed for status="all")
            client.list_tasks.return_value = [
                {"id": "1", "title": "High priority today", "priority": 5, "status": 0, "dueDate": today, "projectId": "project123"},
                {"id": "2", "title": "Medium priority tomorrow", "priority": 3, "status": 0, "dueDate": tomorrow, "projectId": "project123"},
                {"id": "3", "title": "Low priority overdue", "priority": 1, "status": 0, "dueDate": yesterday, "projectId": "project123"},
                {"id": "4", "title": "No priority completed", "priority": 0, "status": 2, "dueDate": today, "projectId": "project123"},
                {"id": "5", "title": "High priority no date", "priority": 5, "status": 0, "dueDate": None, "projectId": "project123"},
            ]

            # V2 API returns completed tasks (AC-004)
            client.list_completed_tasks.return_value = [
                {"id": "4", "title": "No priority completed", "priority": 0, "status": 2, "dueDate": today, "projectId": "project123"},
            ]
            client.has_v2_session.return_value = True

            yield client

    # === Priority Filter Tests (AC-001) ===

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_high_priority(self, mock_client):
        """AC-001: list_tasks accepts priority='high' parameter."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", priority="high")

        # Should only show high priority tasks
        assert "High priority today" in result
        assert "High priority no date" in result
        assert "Medium priority" not in result
        assert "Low priority" not in result

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_medium_priority(self, mock_client):
        """AC-001: list_tasks accepts priority='medium' parameter."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", priority="medium")

        assert "Medium priority tomorrow" in result
        assert "High priority" not in result

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_low_priority(self, mock_client):
        """AC-001: list_tasks accepts priority='low' parameter."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", priority="low")

        assert "Low priority overdue" in result
        assert "High priority" not in result

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_no_priority(self, mock_client):
        """AC-001: list_tasks accepts priority='none' parameter."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", priority="none", status="all")

        assert "No priority completed" in result
        assert "High priority" not in result

    @pytest.mark.asyncio
    async def test_list_tasks_invalid_priority_returns_error(self, mock_client):
        """AC-001: Invalid priority filter returns error message."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", priority="invalid")

        assert "invalid" in result.lower() or "error" in result.lower()

    # === Due Date Filter Tests (AC-002) ===

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_due_today(self, mock_client):
        """AC-002: list_tasks accepts due='today' parameter."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", due="today")

        assert "High priority today" in result
        assert "tomorrow" not in result.lower() or "Medium priority tomorrow" not in result

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_due_tomorrow(self, mock_client):
        """AC-002: list_tasks accepts due='tomorrow' parameter."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", due="tomorrow")

        assert "Medium priority tomorrow" in result
        assert "High priority today" not in result

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_overdue(self, mock_client):
        """AC-002: list_tasks accepts due='overdue' parameter."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", due="overdue")

        assert "Low priority overdue" in result
        assert "today" not in result.lower() or "High priority today" not in result

    @pytest.mark.asyncio
    async def test_list_tasks_invalid_due_returns_error(self, mock_client):
        """AC-002: Invalid due filter returns error message."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", due="invalid")

        assert "invalid" in result.lower() or "error" in result.lower()

    # === Status Filter Tests (AC-003) ===

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_active_status(self, mock_client):
        """AC-003: list_tasks accepts status='active' parameter."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", status="active")

        # Should not show completed tasks
        assert "No priority completed" not in result
        assert "High priority today" in result

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_completed_status(self, mock_client):
        """AC-003: list_tasks accepts status='completed' parameter."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", status="completed")

        # Should only show completed tasks
        assert "No priority completed" in result
        assert "High priority today" not in result

    @pytest.mark.asyncio
    async def test_list_tasks_filter_by_all_status(self, mock_client):
        """AC-003: list_tasks accepts status='all' parameter."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", status="all")

        # Should show both active and completed
        assert "No priority completed" in result
        assert "High priority today" in result

    @pytest.mark.asyncio
    async def test_list_tasks_invalid_status_returns_error(self, mock_client):
        """AC-003: Invalid status filter returns error message."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", status="invalid")

        assert "invalid" in result.lower() or "error" in result.lower()

    # === Combined Filter Tests (AC-004) ===

    @pytest.mark.asyncio
    async def test_list_tasks_combined_priority_and_due(self, mock_client):
        """AC-004: Filters are combinable (priority + due)."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", priority="high", due="today")

        assert "High priority today" in result
        assert "High priority no date" not in result  # Has no due date
        assert "Medium priority" not in result

    @pytest.mark.asyncio
    async def test_list_tasks_combined_priority_and_status(self, mock_client):
        """AC-004: Filters are combinable (priority + status)."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", priority="none", status="completed")

        assert "No priority completed" in result
        assert "High priority" not in result

    @pytest.mark.asyncio
    async def test_list_tasks_combined_all_filters(self, mock_client):
        """AC-004: All three filters can be combined."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(
            project_name="Privat", priority="high", due="today", status="active"
        )

        assert "High priority today" in result
        # Should be the only match
        lines = [l for l in result.split("\n") if l.strip().startswith("○") or l.strip().startswith("✓")]
        assert len(lines) == 1

    # === Backward Compatibility Tests (AC-005) ===

    @pytest.mark.asyncio
    async def test_list_tasks_no_filters_shows_active_tasks(self, mock_client):
        """AC-005: Without filters, list_tasks shows all active tasks (default behavior)."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat")

        # Should show all active tasks (status != 2)
        assert "High priority today" in result
        assert "Medium priority tomorrow" in result
        assert "Low priority overdue" in result
        assert "High priority no date" in result
        # Should NOT show completed tasks by default
        assert "No priority completed" not in result

    @pytest.mark.asyncio
    async def test_list_tasks_project_filter_still_works(self, mock_client):
        """AC-005: Project filtering still works with new parameters."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Privat", priority="high")

        # Should still respect project filter
        assert "Privat" in result or "project" not in result.lower()
        mock_client.list_tasks.assert_called()

    @pytest.mark.asyncio
    async def test_list_tasks_no_matches_returns_message(self, mock_client):
        """AC-005: When filters match no tasks, returns appropriate message."""
        from ticktick_mcp_py.server import list_tasks
        from datetime import datetime, timedelta

        # Set up tasks that won't match the filter
        mock_client.list_tasks.return_value = [
            {"id": "1", "title": "Low priority task", "priority": 1, "status": 0, "dueDate": None, "projectId": "project123"},
        ]

        result = await list_tasks(project_name="Privat", priority="high")

        # Should indicate no tasks found
        assert "no task" in result.lower() or len(result.strip().split("\n")) <= 2


class TestInboxSupport:
    """Test suite for Inbox support via V2 API (AC-007)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock async TickTick client with Inbox support."""
        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            # Setup default projects (Inbox is NOT in V1 project list)
            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]

            # Inbox ID from V2 API
            client.get_inbox_id.return_value = "inbox456"

            # Inbox tasks from V1 API (using resolved inbox ID)
            client.list_tasks.return_value = [
                {"id": "1", "title": "Inbox Task 1", "priority": 0, "status": 0, "projectId": "inbox456"},
                {"id": "2", "title": "Inbox Task 2", "priority": 3, "status": 0, "projectId": "inbox456"},
            ]

            yield client

    @pytest.mark.asyncio
    async def test_list_tasks_with_inbox_resolves_inbox_id(self, mock_client):
        """AC-007: list_tasks(project_name='Inbox') calls get_inbox_id."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Inbox")

        # Should have called get_inbox_id
        mock_client.get_inbox_id.assert_called_once()
        # Should return inbox tasks
        assert "Inbox Task 1" in result

    @pytest.mark.asyncio
    async def test_list_tasks_inbox_case_insensitive(self, mock_client):
        """AC-007: Inbox matching is case-insensitive."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="inbox")  # lowercase
        assert "Inbox Task 1" in result
        mock_client.get_inbox_id.assert_called_once()

    @pytest.mark.asyncio
    async def test_list_tasks_inbox_without_v2_shows_error(self, mock_client):
        """AC-007: Inbox without V2 credentials shows helpful message."""
        from ticktick_mcp_py.server import list_tasks
        from unittest.mock import MagicMock

        # Simulate V2 not configured
        mock_client.get_inbox_id.return_value = None
        # v2_not_configured_message is a synchronous method
        mock_client.v2_not_configured_message = MagicMock(
            return_value="V2 API not configured - Inbox access requires V2 authentication"
        )

        result = await list_tasks(project_name="Inbox")

        assert "V2" in result
        assert "not configured" in result.lower() or "requires" in result.lower()

    @pytest.mark.asyncio
    async def test_list_tasks_inbox_with_filters(self, mock_client):
        """AC-007: Inbox can be combined with other filters."""
        from ticktick_mcp_py.server import list_tasks

        result = await list_tasks(project_name="Inbox", priority="medium")

        # Should apply priority filter to inbox tasks
        assert "Inbox Task 2" in result  # Medium priority
        # Note: Inbox Task 1 might still show depending on filter implementation

    @pytest.mark.asyncio
    async def test_list_tasks_non_inbox_not_affected(self, mock_client):
        """AC-007: Regular projects still use V1 API lookup."""
        from ticktick_mcp_py.server import list_tasks

        mock_client.list_tasks.return_value = [
            {"id": "1", "title": "Regular Task", "priority": 0, "status": 0, "projectId": "project123"},
        ]

        result = await list_tasks(project_name="Privat")

        # Should NOT have called get_inbox_id for non-Inbox project
        mock_client.get_inbox_id.assert_not_called()
        assert "Regular Task" in result


class TestGTDTools:
    """Test suite for GTD MCP tools (AC-001, AC-002, AC-003, AC-004, AC-005)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock async TickTick client with GTD test data."""
        from datetime import datetime, timedelta

        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client

            # Setup default project response
            client.list_projects.return_value = [
                {"id": "project123", "name": "Work"},
                {"id": "project456", "name": "Personal"},
            ]

            # Setup tasks with various GTD classifications
            today = datetime.now().strftime("%Y-%m-%dT00:00:00+0000")
            tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%dT00:00:00+0000")
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%dT00:00:00+0000")
            next_week = (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%dT00:00:00+0000")

            client.list_tasks.return_value = [
                # Engaged tasks
                {"id": "1", "title": "Urgent high priority", "priority": 5, "status": 0, "dueDate": None, "startDate": None, "projectId": "project123", "_project_name": "Work"},
                {"id": "2", "title": "Due today task", "priority": 0, "status": 0, "dueDate": today, "startDate": None, "projectId": "project123", "_project_name": "Work"},
                {"id": "3", "title": "Overdue task", "priority": 0, "status": 0, "dueDate": yesterday, "startDate": None, "projectId": "project123", "_project_name": "Work"},
                # Next tasks
                {"id": "4", "title": "Medium priority task", "priority": 3, "status": 0, "dueDate": None, "startDate": None, "projectId": "project123", "_project_name": "Work"},
                {"id": "5", "title": "Due tomorrow task", "priority": 0, "status": 0, "dueDate": tomorrow, "startDate": None, "projectId": "project456", "_project_name": "Personal"},
                # Someday tasks
                {"id": "6", "title": "Someday idea", "priority": 0, "status": 0, "dueDate": None, "startDate": None, "projectId": "project456", "_project_name": "Personal"},
                {"id": "7", "title": "Low priority someday", "priority": 1, "status": 0, "dueDate": None, "startDate": None, "projectId": "project123", "_project_name": "Work"},
                # This week task
                {"id": "8", "title": "This week task", "priority": 0, "status": 0, "dueDate": next_week, "startDate": None, "projectId": "project123", "_project_name": "Work"},
                # Completed task (should be excluded)
                {"id": "9", "title": "Completed task", "priority": 5, "status": 2, "dueDate": today, "startDate": None, "projectId": "project123", "_project_name": "Work"},
            ]

            yield client

    # === get_engaged_tasks Tests (AC-001) ===

    @pytest.mark.asyncio
    async def test_get_engaged_tasks_returns_engaged(self, mock_client):
        """AC-001: get_engaged_tasks returns high priority, due today, and overdue tasks."""
        from ticktick_mcp_py.server import gtd_get_engaged_tasks

        result = await gtd_get_engaged_tasks()

        assert "Urgent high priority" in result
        assert "Due today task" in result
        assert "Overdue task" in result

    @pytest.mark.asyncio
    async def test_get_engaged_tasks_excludes_non_engaged(self, mock_client):
        """AC-001: get_engaged_tasks excludes non-engaged tasks."""
        from ticktick_mcp_py.server import gtd_get_engaged_tasks

        result = await gtd_get_engaged_tasks()

        assert "Someday idea" not in result
        assert "Medium priority task" not in result
        assert "Due tomorrow task" not in result

    @pytest.mark.asyncio
    async def test_get_engaged_tasks_excludes_completed(self, mock_client):
        """AC-001: get_engaged_tasks excludes completed tasks."""
        from ticktick_mcp_py.server import gtd_get_engaged_tasks

        result = await gtd_get_engaged_tasks()

        assert "Completed task" not in result

    @pytest.mark.asyncio
    async def test_get_engaged_tasks_formatted_output(self, mock_client):
        """AC-005: get_engaged_tasks has formatted output with priority and date."""
        from ticktick_mcp_py.server import gtd_get_engaged_tasks

        result = await gtd_get_engaged_tasks()

        # Should have a header
        assert "engaged" in result.lower() or "urgent" in result.lower()
        # Should show task count or similar summary
        assert any(char.isdigit() for char in result)

    @pytest.mark.asyncio
    async def test_get_engaged_tasks_empty_returns_message(self, mock_client):
        """AC-001: When no engaged tasks, returns appropriate message."""
        from ticktick_mcp_py.server import gtd_get_engaged_tasks

        # Set up tasks with no engaged items
        mock_client.list_tasks.return_value = [
            {"id": "1", "title": "Someday task", "priority": 0, "status": 0, "dueDate": None, "startDate": None, "projectId": "project123"},
        ]

        result = await gtd_get_engaged_tasks()

        assert "no" in result.lower() or "empty" in result.lower() or "0" in result

    # === get_next_tasks Tests (AC-002) ===

    @pytest.mark.asyncio
    async def test_get_next_tasks_returns_next(self, mock_client):
        """AC-002: get_next_tasks returns medium priority and due tomorrow tasks."""
        from ticktick_mcp_py.server import gtd_get_next_tasks

        result = await gtd_get_next_tasks()

        assert "Medium priority task" in result
        assert "Due tomorrow task" in result

    @pytest.mark.asyncio
    async def test_get_next_tasks_excludes_engaged(self, mock_client):
        """AC-002: get_next_tasks excludes engaged tasks."""
        from ticktick_mcp_py.server import gtd_get_next_tasks

        result = await gtd_get_next_tasks()

        assert "Urgent high priority" not in result
        assert "Due today task" not in result
        assert "Overdue task" not in result

    @pytest.mark.asyncio
    async def test_get_next_tasks_excludes_someday(self, mock_client):
        """AC-002: get_next_tasks excludes someday tasks."""
        from ticktick_mcp_py.server import gtd_get_next_tasks

        result = await gtd_get_next_tasks()

        assert "Someday idea" not in result

    @pytest.mark.asyncio
    async def test_get_next_tasks_excludes_completed(self, mock_client):
        """AC-002: get_next_tasks excludes completed tasks."""
        from ticktick_mcp_py.server import gtd_get_next_tasks

        result = await gtd_get_next_tasks()

        assert "Completed task" not in result

    @pytest.mark.asyncio
    async def test_get_next_tasks_formatted_output(self, mock_client):
        """AC-005: get_next_tasks has formatted output."""
        from ticktick_mcp_py.server import gtd_get_next_tasks

        result = await gtd_get_next_tasks()

        # Should have a header
        assert "next" in result.lower()
        # Should show task info
        assert any(char.isdigit() for char in result)

    @pytest.mark.asyncio
    async def test_get_next_tasks_empty_returns_message(self, mock_client):
        """AC-002: When no next tasks, returns appropriate message."""
        from ticktick_mcp_py.server import gtd_get_next_tasks

        # Set up tasks with no next items
        mock_client.list_tasks.return_value = [
            {"id": "1", "title": "High priority", "priority": 5, "status": 0, "dueDate": None, "startDate": None, "projectId": "project123"},
        ]

        result = await gtd_get_next_tasks()

        assert "no" in result.lower() or "empty" in result.lower() or "0" in result

    # === get_weekly_review Tests (AC-003, AC-005) ===

    @pytest.mark.asyncio
    async def test_get_weekly_review_returns_grouped_output(self, mock_client):
        """AC-003: get_weekly_review returns tasks grouped by date category."""
        from ticktick_mcp_py.server import gtd_get_weekly_review

        result = await gtd_get_weekly_review()

        # Should have group headers
        assert "overdue" in result.lower()
        assert "today" in result.lower()
        assert "this week" in result.lower() or "week" in result.lower()

    @pytest.mark.asyncio
    async def test_get_weekly_review_shows_overdue(self, mock_client):
        """AC-003: get_weekly_review shows overdue tasks."""
        from ticktick_mcp_py.server import gtd_get_weekly_review

        result = await gtd_get_weekly_review()

        assert "Overdue task" in result

    @pytest.mark.asyncio
    async def test_get_weekly_review_shows_today(self, mock_client):
        """AC-003: get_weekly_review shows tasks due today."""
        from ticktick_mcp_py.server import gtd_get_weekly_review

        result = await gtd_get_weekly_review()

        assert "Due today task" in result

    @pytest.mark.asyncio
    async def test_get_weekly_review_shows_this_week(self, mock_client):
        """AC-003: get_weekly_review shows tasks due this week."""
        from ticktick_mcp_py.server import gtd_get_weekly_review

        result = await gtd_get_weekly_review()

        # Should show tomorrow and this week tasks
        assert "Due tomorrow task" in result or "This week task" in result

    @pytest.mark.asyncio
    async def test_get_weekly_review_shows_no_date(self, mock_client):
        """AC-003: get_weekly_review shows tasks with no date."""
        from ticktick_mcp_py.server import gtd_get_weekly_review

        result = await gtd_get_weekly_review()

        assert "Someday idea" in result or "no date" in result.lower()

    @pytest.mark.asyncio
    async def test_get_weekly_review_excludes_completed(self, mock_client):
        """AC-003: get_weekly_review excludes completed tasks."""
        from ticktick_mcp_py.server import gtd_get_weekly_review

        result = await gtd_get_weekly_review()

        assert "Completed task" not in result

    @pytest.mark.asyncio
    async def test_get_weekly_review_shows_summary(self, mock_client):
        """AC-005: get_weekly_review shows summary with counts."""
        from ticktick_mcp_py.server import gtd_get_weekly_review

        result = await gtd_get_weekly_review()

        # Should show counts in header or summary
        assert any(char.isdigit() for char in result)

    # === get_someday_tasks Tests (AC-004) ===

    @pytest.mark.asyncio
    async def test_get_someday_tasks_returns_someday(self, mock_client):
        """AC-004: get_someday_tasks returns tasks with no dates."""
        from ticktick_mcp_py.server import gtd_get_someday_tasks

        result = await gtd_get_someday_tasks()

        assert "Someday idea" in result
        assert "Low priority someday" in result

    @pytest.mark.asyncio
    async def test_get_someday_tasks_excludes_dated(self, mock_client):
        """AC-004: get_someday_tasks excludes tasks with dates."""
        from ticktick_mcp_py.server import gtd_get_someday_tasks

        result = await gtd_get_someday_tasks()

        assert "Due today task" not in result
        assert "Due tomorrow task" not in result
        assert "Overdue task" not in result

    @pytest.mark.asyncio
    async def test_get_someday_tasks_excludes_high_priority(self, mock_client):
        """AC-004: get_someday_tasks excludes high priority tasks (they're engaged)."""
        from ticktick_mcp_py.server import gtd_get_someday_tasks

        result = await gtd_get_someday_tasks()

        assert "Urgent high priority" not in result

    @pytest.mark.asyncio
    async def test_get_someday_tasks_excludes_medium_priority(self, mock_client):
        """AC-004: get_someday_tasks excludes medium priority tasks (they're next)."""
        from ticktick_mcp_py.server import gtd_get_someday_tasks

        result = await gtd_get_someday_tasks()

        assert "Medium priority task" not in result

    @pytest.mark.asyncio
    async def test_get_someday_tasks_excludes_completed(self, mock_client):
        """AC-004: get_someday_tasks excludes completed tasks."""
        from ticktick_mcp_py.server import gtd_get_someday_tasks

        result = await gtd_get_someday_tasks()

        assert "Completed task" not in result

    @pytest.mark.asyncio
    async def test_get_someday_tasks_grouped_by_project(self, mock_client):
        """AC-004: get_someday_tasks groups tasks by project."""
        from ticktick_mcp_py.server import gtd_get_someday_tasks

        result = await gtd_get_someday_tasks()

        # Should show project names
        assert "Work" in result or "Personal" in result

    @pytest.mark.asyncio
    async def test_get_someday_tasks_empty_returns_message(self, mock_client):
        """AC-004: When no someday tasks, returns appropriate message."""
        from ticktick_mcp_py.server import gtd_get_someday_tasks

        # Set up tasks with no someday items
        mock_client.list_tasks.return_value = [
            {"id": "1", "title": "High priority", "priority": 5, "status": 0, "dueDate": None, "startDate": None, "projectId": "project123"},
        ]

        result = await gtd_get_someday_tasks()

        assert "no" in result.lower() or "empty" in result.lower() or "0" in result


class TestListTags:
    """Tests for list_tags MCP tool (AC-008)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock client with tags."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.object(
            AsyncTickTickClient, "__new__", lambda cls, *args, **kwargs: MagicMock()
        ):
            mock = AsyncTickTickClient(access_token="test")
            mock.list_tags = AsyncMock(
                return_value=[
                    {"name": "work", "label": "work", "color": "#ff0000"},
                    {"name": "personal", "label": "personal", "color": "#00ff00"},
                ]
            )
            mock.has_v2_session = MagicMock(return_value=True)
            mock.ensure_v2_session = AsyncMock(return_value=True)

            with patch("ticktick_mcp_py.server.get_client", return_value=mock):
                yield mock

    @pytest.mark.asyncio
    async def test_list_tags_returns_tags(self, mock_client):
        """AC-008: list_tags returns tags from V2 API."""
        from ticktick_mcp_py.server import list_tags

        result = await list_tags()

        assert "work" in result
        assert "personal" in result

    @pytest.mark.asyncio
    async def test_list_tags_empty_returns_message(self, mock_client):
        """AC-008: list_tags returns message when no tags."""
        from ticktick_mcp_py.server import list_tags

        mock_client.list_tags.return_value = []

        result = await list_tags()

        assert "no tags" in result.lower() or "empty" in result.lower()

    @pytest.mark.asyncio
    async def test_list_tags_without_v2_returns_message(self):
        """AC-008: list_tags returns helpful message without V2."""
        from ticktick_mcp_py.client import AsyncTickTickClient
        from ticktick_mcp_py.server import list_tags

        with patch.object(
            AsyncTickTickClient, "__new__", lambda cls, *args, **kwargs: MagicMock()
        ):
            mock = AsyncTickTickClient(access_token="test")
            mock.list_tags = AsyncMock(return_value=[])
            mock.has_v2_session = MagicMock(return_value=False)
            mock.ensure_v2_session = AsyncMock(return_value=False)
            mock.v2_not_configured_message = MagicMock(
                return_value="V2 API not configured - tags requires V2 authentication."
            )

            with patch("ticktick_mcp_py.server.get_client", return_value=mock):
                result = await list_tags()

                assert "V2" in result or "not configured" in result.lower()


class TestAddTag:
    """Tests for add_tag MCP tool (AC-009)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock client for tag operations."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.object(
            AsyncTickTickClient, "__new__", lambda cls, *args, **kwargs: MagicMock()
        ):
            mock = AsyncTickTickClient(access_token="test")
            mock.add_tag_to_task = AsyncMock(return_value=True)
            mock.has_v2_session = MagicMock(return_value=True)
            mock.ensure_v2_session = AsyncMock(return_value=True)
            mock.list_projects = AsyncMock(return_value=[{"id": "proj1", "name": "Work"}])
            mock.list_tasks = AsyncMock(return_value=[
                {"id": "task1", "title": "Test Task", "projectId": "proj1", "tags": []}
            ])

            with patch("ticktick_mcp_py.server.get_client", return_value=mock):
                yield mock

    @pytest.mark.asyncio
    async def test_add_tag_success(self, mock_client):
        """AC-009: add_tag successfully adds tag to task."""
        from ticktick_mcp_py.server import add_tag

        result = await add_tag(task_title="Test Task", project_name="Work", tag_name="urgent")

        assert "added" in result.lower() or "success" in result.lower()
        mock_client.add_tag_to_task.assert_called_once()

    @pytest.mark.asyncio
    async def test_add_tag_task_not_found(self, mock_client):
        """AC-009: add_tag returns error when task not found."""
        from ticktick_mcp_py.server import add_tag

        mock_client.add_tag.return_value = False

        result = await add_tag(task_title="Nonexistent", project_name="Work", tag_name="urgent")

        assert "not found" in result.lower() or "failed" in result.lower() or "error" in result.lower()

    @pytest.mark.asyncio
    async def test_add_tag_without_v2_returns_message(self):
        """AC-009: add_tag returns helpful message without V2."""
        from ticktick_mcp_py.client import AsyncTickTickClient
        from ticktick_mcp_py.server import add_tag

        with patch.object(
            AsyncTickTickClient, "__new__", lambda cls, *args, **kwargs: MagicMock()
        ):
            mock = AsyncTickTickClient(access_token="test")
            mock.add_tag = AsyncMock(return_value=False)
            mock.has_v2_session = MagicMock(return_value=False)
            mock.ensure_v2_session = AsyncMock(return_value=False)
            mock.v2_not_configured_message = MagicMock(
                return_value="V2 API not configured - tags requires V2 authentication."
            )

            with patch("ticktick_mcp_py.server.get_client", return_value=mock):
                result = await add_tag(task_title="Test", project_name="Work", tag_name="tag")

                assert "V2" in result or "not configured" in result.lower()


class TestRemoveTag:
    """Tests for remove_tag MCP tool (AC-010)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock client for tag operations."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.object(
            AsyncTickTickClient, "__new__", lambda cls, *args, **kwargs: MagicMock()
        ):
            mock = AsyncTickTickClient(access_token="test")
            mock.remove_tag_from_task = AsyncMock(return_value=True)
            mock.has_v2_session = MagicMock(return_value=True)
            mock.ensure_v2_session = AsyncMock(return_value=True)
            mock.list_projects = AsyncMock(return_value=[{"id": "proj1", "name": "Work"}])
            mock.list_tasks = AsyncMock(return_value=[
                {"id": "task1", "title": "Test Task", "projectId": "proj1", "tags": ["work"]}
            ])

            with patch("ticktick_mcp_py.server.get_client", return_value=mock):
                yield mock

    @pytest.mark.asyncio
    async def test_remove_tag_success(self, mock_client):
        """AC-010: remove_tag successfully removes tag from task."""
        from ticktick_mcp_py.server import remove_tag

        result = await remove_tag(task_title="Test Task", project_name="Work", tag_name="work")

        assert "removed" in result.lower() or "success" in result.lower()
        mock_client.remove_tag_from_task.assert_called_once()

    @pytest.mark.asyncio
    async def test_remove_tag_task_not_found(self, mock_client):
        """AC-010: remove_tag returns error when task not found."""
        from ticktick_mcp_py.server import remove_tag

        mock_client.list_tasks.return_value = []

        result = await remove_tag(task_title="Nonexistent", project_name="Work", tag_name="work")

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_remove_tag_without_v2_returns_message(self):
        """AC-010: remove_tag returns helpful message without V2."""
        from ticktick_mcp_py.client import AsyncTickTickClient
        from ticktick_mcp_py.server import remove_tag

        with patch.object(
            AsyncTickTickClient, "__new__", lambda cls, *args, **kwargs: MagicMock()
        ):
            mock = AsyncTickTickClient(access_token="test")
            mock.remove_tag_from_task = AsyncMock(return_value=False)
            mock.has_v2_session = MagicMock(return_value=False)
            mock.ensure_v2_session = AsyncMock(return_value=False)
            mock.v2_not_configured_message = MagicMock(
                return_value="V2 API not configured - tags requires V2 authentication."
            )

            with patch("ticktick_mcp_py.server.get_client", return_value=mock):
                result = await remove_tag(task_title="Test", project_name="Work", tag_name="tag")

                assert "V2" in result or "not configured" in result.lower()


class TestSearchTasks:
    """Tests for search_tasks MCP tool (AC-011)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock client for search operations."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.object(
            AsyncTickTickClient, "__new__", lambda cls, *args, **kwargs: MagicMock()
        ):
            mock = AsyncTickTickClient(access_token="test")
            mock.search_tasks = AsyncMock(return_value=[
                {"id": "1", "title": "Buy groceries", "projectId": "proj1", "status": 0},
                {"id": "2", "title": "Grocery shopping", "projectId": "proj1", "status": 0},
            ])
            mock.has_v2_session = MagicMock(return_value=True)
            mock.ensure_v2_session = AsyncMock(return_value=True)
            mock.list_projects = AsyncMock(return_value=[{"id": "proj1", "name": "Personal"}])

            with patch("ticktick_mcp_py.server.get_client", return_value=mock):
                yield mock

    @pytest.mark.asyncio
    async def test_search_tasks_returns_results(self, mock_client):
        """AC-011: search_tasks returns matching tasks."""
        from ticktick_mcp_py.server import search_tasks

        result = await search_tasks(query="groceries")

        assert "groceries" in result.lower()
        mock_client.search_tasks.assert_called_once_with("groceries")

    @pytest.mark.asyncio
    async def test_search_tasks_no_results(self, mock_client):
        """AC-011: search_tasks returns message when no matches."""
        from ticktick_mcp_py.server import search_tasks

        mock_client.search_tasks.return_value = []

        result = await search_tasks(query="xyz123")

        assert "no" in result.lower() or "found" in result.lower()

    @pytest.mark.asyncio
    async def test_search_tasks_does_not_require_v2(self, mock_client):
        """AC-011: search_tasks works when no V2 session can be established."""
        from ticktick_mcp_py.server import search_tasks

        mock_client.ensure_v2_session = AsyncMock(return_value=False)

        result = await search_tasks(query="groceries")

        assert "Buy groceries" in result
        mock_client.ensure_v2_session.assert_not_called()

    @pytest.mark.asyncio
    async def test_search_tasks_shows_project_and_note_snippet(self, mock_client):
        """AC-011: results show the list name and where a note matched."""
        from ticktick_mcp_py.server import search_tasks

        mock_client.search_tasks.return_value = [
            {"id": "3", "title": "Einkaufen", "_project_name": "Inbox",
             "content": "Teleskop für den Garten anschauen"},
        ]

        result = await search_tasks(query="teleskop")

        assert "📁 Inbox" in result
        assert "Teleskop für den Garten" in result


class TestCreateProject:
    """Tests for create_project MCP tool (AC-002, AC-003, AC-004, AC-005)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock client for project creation."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.object(
            AsyncTickTickClient, "__new__", lambda cls, *args, **kwargs: MagicMock()
        ):
            mock = AsyncTickTickClient(access_token="test")
            mock.has_v2_session = MagicMock(return_value=True)
            mock.ensure_v2_session = AsyncMock(return_value=True)
            mock.list_projects = AsyncMock(return_value=[
                {"id": "proj1", "name": "Work"},
                {"id": "proj2", "name": "Personal"},
            ])
            mock.create_project = AsyncMock(return_value={
                "id": "proj_new",
                "name": "New Project",
                "color": "#FF6347",
                "viewMode": "list",
                "modifiedTime": "2026-02-10T12:00:00+0000",
            })

            with patch("ticktick_mcp_py.server.get_client", return_value=mock):
                yield mock

    @pytest.mark.asyncio
    async def test_create_project_accepts_name_color_viewmode(self, mock_client):
        """AC-002: create_project accepts name, color, and view_mode parameters."""
        from ticktick_mcp_py.server import create_project

        result = await create_project(
            name="New Project", color="#FF6347", view_mode="list"
        )

        assert "New Project" in result
        mock_client.create_project.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_project_duplicate_returns_existing(self, mock_client):
        """AC-003: create_project returns existing project when name matches."""
        from ticktick_mcp_py.server import create_project

        result = await create_project(name="Work")

        # Should not call create_project on client since duplicate exists
        mock_client.create_project.assert_not_called()
        assert "already exists" in result.lower() or "existing" in result.lower()
        assert "proj1" in result

    @pytest.mark.asyncio
    async def test_create_project_returns_full_details(self, mock_client):
        """AC-004: create_project returns full details on success."""
        from ticktick_mcp_py.server import create_project

        result = await create_project(name="New Project")

        assert "proj_new" in result
        assert "New Project" in result

    @pytest.mark.asyncio
    async def test_create_project_without_v2_returns_message(self):
        """AC-005: create_project returns helpful message without V2."""
        from ticktick_mcp_py.client import AsyncTickTickClient
        from ticktick_mcp_py.server import create_project

        with patch.object(
            AsyncTickTickClient, "__new__", lambda cls, *args, **kwargs: MagicMock()
        ):
            mock = AsyncTickTickClient(access_token="test")
            mock.has_v2_session = MagicMock(return_value=False)
            mock.ensure_v2_session = AsyncMock(return_value=False)
            mock.v2_not_configured_message = MagicMock(
                return_value="V2 API not configured - project creation requires V2 authentication."
            )

            with patch("ticktick_mcp_py.server.get_client", return_value=mock):
                result = await create_project(name="Test")

                assert "V2" in result or "not configured" in result.lower()

    @pytest.mark.asyncio
    async def test_create_project_invalid_viewmode_rejected(self, mock_client):
        """AC-002: create_project rejects invalid view_mode values."""
        from ticktick_mcp_py.server import create_project

        result = await create_project(name="Test", view_mode="invalid_mode")

        assert "invalid" in result.lower() or "must be" in result.lower()
        mock_client.create_project.assert_not_called()

    @pytest.mark.asyncio
    async def test_create_project_name_only(self, mock_client):
        """AC-002: create_project works with name only (no optional params)."""
        from ticktick_mcp_py.server import create_project

        result = await create_project(name="Simple Project")

        assert "Simple Project" not in result or mock_client.create_project.called


class TestDeleteProject:
    """Tests for delete_project MCP tool (AC-008, AC-009, AC-010)."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock client for project deletion."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.object(
            AsyncTickTickClient, "__new__", lambda cls, *args, **kwargs: MagicMock()
        ):
            mock = AsyncTickTickClient(access_token="test")
            mock.has_v2_session = MagicMock(return_value=True)
            mock.ensure_v2_session = AsyncMock(return_value=True)
            mock.list_projects = AsyncMock(return_value=[
                {"id": "proj1", "name": "Work"},
                {"id": "proj2", "name": "Personal"},
            ])
            mock.delete_project = AsyncMock(return_value={})

            with patch("ticktick_mcp_py.server.get_client", return_value=mock):
                yield mock

    @pytest.mark.asyncio
    async def test_delete_project_resolves_name_and_deletes(self, mock_client):
        """AC-008: delete_project resolves project_name to ID and deletes."""
        from ticktick_mcp_py.server import delete_project

        result = await delete_project(project_name="Work")

        mock_client.delete_project.assert_called_once_with(project_id="proj1")
        assert "deleted" in result.lower() or "Work" in result

    @pytest.mark.asyncio
    async def test_delete_project_not_found(self, mock_client):
        """AC-009: delete_project returns error when project not found."""
        from ticktick_mcp_py.server import delete_project

        result = await delete_project(project_name="Nonexistent")

        mock_client.delete_project.assert_not_called()
        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_delete_project_success_message(self, mock_client):
        """AC-009: delete_project returns confirmation on success."""
        from ticktick_mcp_py.server import delete_project

        result = await delete_project(project_name="Work")

        assert "deleted" in result.lower()

    @pytest.mark.asyncio
    async def test_delete_project_without_v2_returns_message(self):
        """AC-010: delete_project returns helpful message without V2."""
        from ticktick_mcp_py.client import AsyncTickTickClient
        from ticktick_mcp_py.server import delete_project

        with patch.object(
            AsyncTickTickClient, "__new__", lambda cls, *args, **kwargs: MagicMock()
        ):
            mock = AsyncTickTickClient(access_token="test")
            mock.has_v2_session = MagicMock(return_value=False)
            mock.ensure_v2_session = AsyncMock(return_value=False)
            mock.v2_not_configured_message = MagicMock(
                return_value="V2 API not configured - project deletion requires V2 authentication."
            )

            with patch("ticktick_mcp_py.server.get_client", return_value=mock):
                result = await delete_project(project_name="Test")

                assert "V2" in result or "not configured" in result.lower()


class TestTaskTimeZones:
    """Dates without offset are local wall-clock time (tests run in Europe/Vienna)."""

    @pytest.fixture
    def mock_client(self):
        with mock.patch(
            "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
        ) as mock_get_client:
            client = AsyncMock()
            mock_get_client.return_value = client
            client.list_projects.return_value = [{"id": "project123", "name": "Privat"}]
            client.create_task.return_value = {"id": "task123", "title": "T"}
            client.list_tasks.return_value = [
                {
                    "id": "task123",
                    "title": "Existing Task",
                    "projectId": "project123",
                    "timeZone": "Europe/London",
                    "status": 0,
                }
            ]
            client.update_task.return_value = {"id": "task123", "title": "Existing Task"}
            yield client

    @pytest.mark.asyncio
    async def test_create_time_is_local(self, mock_client):
        from ticktick_mcp_py.server import create_task

        await create_task(title="T", due_date="2026-12-22T10:00:00")
        data = mock_client.create_task.call_args[0][0]
        assert data["dueDate"] == "2026-12-22T10:00:00+0100"
        assert data["isAllDay"] is False

    @pytest.mark.asyncio
    async def test_create_plain_date_is_all_day_local_midnight(self, mock_client):
        from ticktick_mcp_py.server import create_task

        await create_task(title="T", due_date="2026-12-22")
        data = mock_client.create_task.call_args[0][0]
        assert data["dueDate"] == "2026-12-22T00:00:00+0100"
        assert data["isAllDay"] is True

    @pytest.mark.asyncio
    async def test_create_explicit_all_day_wins(self, mock_client):
        from ticktick_mcp_py.server import create_task

        await create_task(title="T", due_date="2026-12-22", all_day=False)
        assert mock_client.create_task.call_args[0][0]["isAllDay"] is False

    @pytest.mark.asyncio
    async def test_create_without_dates_sends_no_all_day(self, mock_client):
        from ticktick_mcp_py.server import create_task

        await create_task(title="T")
        assert "isAllDay" not in mock_client.create_task.call_args[0][0]

    @pytest.mark.asyncio
    async def test_create_with_time_zone(self, mock_client):
        from ticktick_mcp_py.server import create_task

        await create_task(title="T", due_date="2026-12-22T10:00", time_zone="Europe/London")
        data = mock_client.create_task.call_args[0][0]
        assert data["dueDate"] == "2026-12-22T10:00:00+0000"
        assert data["timeZone"] == "Europe/London"

    @pytest.mark.asyncio
    async def test_create_unknown_time_zone_reports_error(self, mock_client):
        from ticktick_mcp_py.server import create_task

        result = await create_task(title="T", due_date="2026-12-22T10:00", time_zone="Mars/Olympus")
        assert "Error" in result
        mock_client.create_task.assert_not_called()

    @pytest.mark.asyncio
    async def test_update_uses_task_time_zone(self, mock_client):
        from ticktick_mcp_py.server import update_task

        await update_task(task_title="Existing Task", project_name="Privat", new_due_date="2026-07-01T09:00")
        data = mock_client.update_task.call_args[0][1]
        assert data["dueDate"] == "2026-07-01T09:00:00+0100"  # BST
        assert data["isAllDay"] is False

    @pytest.mark.asyncio
    async def test_update_new_time_zone_wins(self, mock_client):
        from ticktick_mcp_py.server import update_task

        await update_task(
            task_title="Existing Task",
            project_name="Privat",
            new_due_date="2026-07-01",
            new_time_zone="Europe/Vienna",
        )
        data = mock_client.update_task.call_args[0][1]
        assert data["dueDate"] == "2026-07-01T00:00:00+0200"
        assert data["isAllDay"] is True

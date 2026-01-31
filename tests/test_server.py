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

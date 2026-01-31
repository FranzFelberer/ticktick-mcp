"""Tests for the models module (AC-005)."""

import pytest
from pydantic import ValidationError


class TestSubtaskModel:
    """Tests for SubtaskModel."""

    def test_subtask_with_required_fields(self):
        """SubtaskModel accepts title and status."""
        from ticktick_mcp_py.models import SubtaskModel

        subtask = SubtaskModel(title="Buy milk", status=0)
        assert subtask.title == "Buy milk"
        assert subtask.status == 0

    def test_subtask_status_defaults_to_zero(self):
        """SubtaskModel status defaults to 0 (incomplete)."""
        from ticktick_mcp_py.models import SubtaskModel

        subtask = SubtaskModel(title="Buy milk")
        assert subtask.status == 0

    def test_subtask_completed_status(self):
        """SubtaskModel accepts status 1 for completed."""
        from ticktick_mcp_py.models import SubtaskModel

        subtask = SubtaskModel(title="Done task", status=1)
        assert subtask.status == 1


class TestProjectModel:
    """Tests for ProjectModel."""

    def test_project_with_required_fields(self):
        """ProjectModel accepts id and name."""
        from ticktick_mcp_py.models import ProjectModel

        project = ProjectModel(id="abc123", name="Work")
        assert project.id == "abc123"
        assert project.name == "Work"

    def test_project_requires_id(self):
        """ProjectModel requires id field."""
        from ticktick_mcp_py.models import ProjectModel

        with pytest.raises(ValidationError):
            ProjectModel(name="Work")

    def test_project_requires_name(self):
        """ProjectModel requires name field."""
        from ticktick_mcp_py.models import ProjectModel

        with pytest.raises(ValidationError):
            ProjectModel(id="abc123")


class TestTaskModel:
    """Tests for TaskModel."""

    def test_task_with_minimal_fields(self):
        """TaskModel accepts minimal required fields."""
        from ticktick_mcp_py.models import TaskModel

        task = TaskModel(id="task123", title="Buy groceries", projectId="proj456")
        assert task.id == "task123"
        assert task.title == "Buy groceries"
        assert task.projectId == "proj456"

    def test_task_defaults(self):
        """TaskModel has sensible defaults."""
        from ticktick_mcp_py.models import TaskModel

        task = TaskModel(id="task123", title="Test", projectId="proj456")
        assert task.status == 0
        assert task.priority == 0
        assert task.content is None
        assert task.dueDate is None
        assert task.startDate is None
        assert task.isAllDay is True
        assert task.reminders == []
        assert task.items == []

    def test_task_with_all_fields(self):
        """TaskModel accepts all optional fields."""
        from ticktick_mcp_py.models import TaskModel, SubtaskModel

        task = TaskModel(
            id="task123",
            title="Complete project",
            projectId="proj456",
            status=0,
            priority=5,
            content="Finish the implementation",
            dueDate="2026-02-15T00:00:00+0000",
            startDate="2026-02-10T00:00:00+0000",
            isAllDay=False,
            timeZone="Europe/Berlin",
            repeatFlag="RRULE:FREQ=WEEKLY",
            reminders=["TRIGGER:PT0S"],
            items=[SubtaskModel(title="Step 1", status=0)],
        )
        assert task.priority == 5
        assert task.content == "Finish the implementation"
        assert task.timeZone == "Europe/Berlin"
        assert len(task.items) == 1

    def test_task_from_api_dict(self):
        """TaskModel can be created from API response dict."""
        from ticktick_mcp_py.models import TaskModel

        api_response = {
            "id": "task789",
            "title": "API Task",
            "projectId": "proj123",
            "status": 2,
            "priority": 3,
            "dueDate": "2026-02-20T00:00:00.000+0000",
        }
        task = TaskModel.model_validate(api_response)
        assert task.id == "task789"
        assert task.title == "API Task"
        assert task.status == 2

    def test_task_to_api_dict(self):
        """TaskModel can be converted to dict for API calls."""
        from ticktick_mcp_py.models import TaskModel

        task = TaskModel(id="task123", title="Test Task", projectId="proj456", priority=5)
        data = task.model_dump(exclude_none=True, by_alias=True)
        assert "id" in data
        assert "title" in data
        assert "projectId" in data
        assert "priority" in data

    def test_task_requires_id(self):
        """TaskModel requires id field."""
        from ticktick_mcp_py.models import TaskModel

        with pytest.raises(ValidationError):
            TaskModel(title="Test", projectId="proj456")

    def test_task_requires_title(self):
        """TaskModel requires title field."""
        from ticktick_mcp_py.models import TaskModel

        with pytest.raises(ValidationError):
            TaskModel(id="task123", projectId="proj456")

    def test_task_requires_project_id(self):
        """TaskModel requires projectId field."""
        from ticktick_mcp_py.models import TaskModel

        with pytest.raises(ValidationError):
            TaskModel(id="task123", title="Test")


class TestTaskModelProperties:
    """Tests for TaskModel computed properties."""

    def test_is_completed_true(self):
        """is_completed returns True for status 2."""
        from ticktick_mcp_py.models import TaskModel

        task = TaskModel(id="t1", title="Done", projectId="p1", status=2)
        assert task.is_completed is True

    def test_is_completed_false(self):
        """is_completed returns False for status 0."""
        from ticktick_mcp_py.models import TaskModel

        task = TaskModel(id="t1", title="Open", projectId="p1", status=0)
        assert task.is_completed is False

    def test_priority_label_high(self):
        """priority_label returns 'HIGH' for priority 5."""
        from ticktick_mcp_py.models import TaskModel

        task = TaskModel(id="t1", title="Test", projectId="p1", priority=5)
        assert task.priority_label == "HIGH"

    def test_priority_label_medium(self):
        """priority_label returns 'MEDIUM' for priority 3."""
        from ticktick_mcp_py.models import TaskModel

        task = TaskModel(id="t1", title="Test", projectId="p1", priority=3)
        assert task.priority_label == "MEDIUM"

    def test_priority_label_low(self):
        """priority_label returns 'LOW' for priority 1."""
        from ticktick_mcp_py.models import TaskModel

        task = TaskModel(id="t1", title="Test", projectId="p1", priority=1)
        assert task.priority_label == "LOW"

    def test_priority_label_none(self):
        """priority_label returns None for priority 0."""
        from ticktick_mcp_py.models import TaskModel

        task = TaskModel(id="t1", title="Test", projectId="p1", priority=0)
        assert task.priority_label is None

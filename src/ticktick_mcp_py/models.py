"""Pydantic models for TickTick API data (AC-005).

This module contains type-safe models for:
- SubtaskModel: Individual subtask/checklist item
- ProjectModel: TickTick project/list
- TaskModel: Main task with all fields
"""

from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class SubtaskModel(BaseModel):
    """Model for a subtask (checklist item) within a task.

    Attributes:
        title: The subtask title
        status: 0 = incomplete, 1 = completed
    """

    title: str
    status: int = 0


class ProjectModel(BaseModel):
    """Model for a TickTick project/list.

    Attributes:
        id: Unique project identifier
        name: Project display name
    """

    id: str
    name: str


class TaskModel(BaseModel):
    """Model for a TickTick task.

    Attributes:
        id: Unique task identifier
        title: Task title
        projectId: ID of the containing project
        status: 0 = open, 2 = completed
        priority: 0 = none, 1 = low, 3 = medium, 5 = high
        content: Task description/notes
        dueDate: Due date in ISO format
        startDate: Start date in ISO format
        isAllDay: Whether task is all-day (no specific time)
        timeZone: Timezone for the task
        repeatFlag: RRULE recurrence string
        reminders: List of reminder trigger strings
        items: List of subtasks
    """

    id: str
    title: str
    projectId: str
    status: int = 0
    priority: int = 0
    content: Optional[str] = None
    dueDate: Optional[str] = None
    startDate: Optional[str] = None
    isAllDay: bool = True
    timeZone: Optional[str] = None
    repeatFlag: Optional[str] = None
    reminders: List[str] = Field(default_factory=list)
    items: List[SubtaskModel] = Field(default_factory=list)

    @property
    def is_completed(self) -> bool:
        """Check if task is completed (status == 2)."""
        return self.status == 2

    @property
    def priority_label(self) -> Optional[str]:
        """Get human-readable priority label."""
        priority_map = {5: "HIGH", 3: "MEDIUM", 1: "LOW"}
        return priority_map.get(self.priority)

    # Allow extra fields from API (like _project_name)
    model_config = ConfigDict(extra="ignore")

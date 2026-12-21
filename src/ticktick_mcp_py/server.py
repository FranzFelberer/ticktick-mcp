"""TickTick MCP Server - Tool definitions only (AC-006).

This module contains only MCP tool definitions.
All utility functions, models, and client logic are in separate modules.
"""

import re
from datetime import date as date_type, timedelta
from typing import Optional, List, Dict, Any
from mcp.server.fastmcp import FastMCP

from ticktick_mcp_py.client import get_client
from ticktick_mcp_py.utils import (
    format_date,
    format_date_for_api,
    is_date_only,
    format_api_error,
    find_task_by_title,
    MatchMode,
    date_to_stamp,
    stamp_to_date,
)
from ticktick_mcp_py.filters import apply_filters
from ticktick_mcp_py.gtd import (
    get_engaged_tasks as gtd_engaged,
    get_next_tasks as gtd_next,
    is_someday,
    classify_for_weekly_review,
)

# Initialize FastMCP
mcp = FastMCP("TickTick-Py")


def _infer_all_day(*dates: Optional[str]) -> Optional[bool]:
    """All-day if every given date is a plain YYYY-MM-DD; None if no date given."""
    given = [d for d in dates if d]
    if not given:
        return None
    return all(is_date_only(d) for d in given)


@mcp.tool()
async def create_task(
    title: str,
    project_name: str = "Privat",
    content: Optional[str] = None,
    priority: int = 0,
    start_date: Optional[str] = None,
    due_date: Optional[str] = None,
    time_zone: Optional[str] = None,
    all_day: Optional[bool] = None,
    repeat: Optional[str] = None,
    reminders: Optional[List[str]] = None,
    items: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """
    Creates a task in TickTick.

    Args:
        title: The title of the task
        project_name: Name of the project (default: Privat)
        content: Description of the task
        priority: Priority level (0: None, 1: Low, 3: Medium, 5: High)
        start_date: Start date/time (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS), local
            wall-clock time in time_zone (default: the server's local time zone)
        due_date: Due date/time (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS), as start_date
        time_zone: Timezone (e.g., 'America/Los_Angeles', 'Europe/London')
        all_day: Whether this is an all-day task (True/False). Default: True if
            only plain dates are given, False if a time is given
        repeat: Recurrence rule (e.g., 'RRULE:FREQ=MONTHLY;INTERVAL=3' for every 3 months)
        reminders: List of reminder triggers (e.g., ['TRIGGER:PT0S', 'TRIGGER:P0DT1H0M0S'])
        items: List of subtasks (e.g., [{'title': 'Subtask 1'}, {'title': 'Subtask 2', 'status': 0}])
    """
    try:
        client = await get_client()

        # Find project ID
        projects = await client.list_projects()
        project = next(
            (p for p in projects if p["name"].lower() == project_name.lower()), None
        )

        if not project:
            available_projects = ", ".join([p["name"] for p in projects])
            return f"Project '{project_name}' not found. Available projects: {available_projects}"

        # Build task data according to Open API spec
        task_data = {"title": title, "projectId": project["id"]}

        if content:
            task_data["content"] = content

        if priority:
            task_data["priority"] = priority

        if start_date:
            task_data["startDate"] = format_date_for_api(start_date, time_zone)

        if due_date:
            task_data["dueDate"] = format_date_for_api(due_date, time_zone)

        if time_zone:
            task_data["timeZone"] = time_zone

        if all_day is None:
            all_day = _infer_all_day(start_date, due_date)
        if all_day is not None:
            task_data["isAllDay"] = all_day

        if repeat:
            task_data["repeatFlag"] = repeat

        if reminders:
            task_data["reminders"] = reminders

        if items:
            task_data["items"] = items

        created_task = await client.create_task(task_data)
        return f"Task created: {created_task.get('title')} (ID: {created_task.get('id')})"
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def list_projects() -> str:
    """Lists all TickTick projects."""
    try:
        client = await get_client()
        projects = await client.list_projects()
        return "\n".join([f"- {p['name']} (ID: {p['id']})" for p in projects])
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def list_tasks(
    project_name: Optional[str] = None,
    priority: Optional[str] = None,
    due: Optional[str] = None,
    status: Optional[str] = None,
) -> str:
    """
    Lists all tasks, optionally filtered by project, priority, due date, and status.

    Args:
        project_name: Optional name of project to filter tasks by. If not provided,
            returns tasks from all projects.
        priority: Filter by priority level:
            - "high" (priority 5)
            - "medium" (priority 3)
            - "low" (priority 1)
            - "none" (priority 0)
        due: Filter by due date:
            - "today" - due today
            - "tomorrow" - due tomorrow
            - "this_week" - due within 7 days
            - "overdue" - past due date
            - "upcoming" - any future due date
        status: Filter by completion status:
            - "active" - incomplete tasks (default)
            - "completed" - completed tasks only
            - "all" - all tasks regardless of status

    Filters can be combined (e.g., priority="high", due="today" returns
    high priority tasks due today).
    """
    try:
        client = await get_client()

        # Get all projects for ID lookup and name enrichment
        projects = await client.list_projects()
        project_map = {p["id"]: p["name"] for p in projects}

        # Handle special "Inbox" project via V2 API (AC-007)
        is_inbox = project_name and project_name.lower() == "inbox"
        if is_inbox:
            inbox_id = await client.get_inbox_id()
            if inbox_id is None:
                return client.v2_not_configured_message("Inbox access")
            project_id = inbox_id
            project_map[inbox_id] = "Inbox"
        else:
            # If project name is provided, find the project ID
            project_id = None
            if project_name:
                project = next(
                    (p for p in projects if p["name"].lower() == project_name.lower()), None
                )

                if not project:
                    available_projects = ", ".join([p["name"] for p in projects])
                    return f"Project '{project_name}' not found. Available projects: {available_projects}"

                project_id = project["id"]

        # Handle completed tasks via V2 API (AC-004)
        if status == "completed":
            tasks = await client.list_completed_tasks(project_id)

            if not tasks:
                # Check if V2 is not configured
                if not client.has_v2_session():
                    return client.v2_not_configured_message("completed tasks")
                if project_name:
                    return f"No completed tasks found in project '{project_name}'"
                return "No completed tasks found"

            # Add project name to completed tasks
            for task in tasks:
                pid = task.get("projectId")
                if pid and pid in project_map:
                    task["_project_name"] = project_map[pid]

            # Apply other filters (priority, due) but not status
            try:
                tasks = apply_filters(tasks, priority=priority, due=due, status="all")
            except ValueError as e:
                return f"Filter error: {e}"
        else:
            # Get active tasks via V1 API
            tasks = await client.list_tasks(project_id)

            if not tasks:
                if project_name:
                    return f"No tasks found in project '{project_name}'"
                else:
                    return "No tasks found"

            # Apply filters (AC-001, AC-002, AC-003, AC-004, AC-005)
            try:
                tasks = apply_filters(tasks, priority=priority, due=due, status=status)
            except ValueError as e:
                return f"Filter error: {e}"

        if not tasks:
            filter_desc = []
            if priority:
                filter_desc.append(f"priority={priority}")
            if due:
                filter_desc.append(f"due={due}")
            if status:
                filter_desc.append(f"status={status}")
            filter_str = ", ".join(filter_desc) if filter_desc else "default"
            return f"No tasks found matching filters ({filter_str})"

        # Format output
        result = []
        if project_name:
            result.append(f"Tasks in '{project_name}':")
        else:
            result.append("All tasks:")

        for task in tasks:
            title = task.get("title", "Untitled")
            status = "✓" if task.get("status") == 2 else "○"
            priority = task.get("priority", 0)
            priority_str = ""
            if priority == 5:
                priority_str = " [HIGH]"
            elif priority == 3:
                priority_str = " [MEDIUM]"
            elif priority == 1:
                priority_str = " [LOW]"

            # Format due date from API (use dueDate or startDate)
            # Include time for non-all-day tasks
            due_date_str = ""
            due_date = task.get("dueDate") or task.get("startDate")
            if due_date:
                is_all_day = task.get("isAllDay", True)
                formatted = format_date(due_date, include_time=not is_all_day)
                if formatted:
                    due_date_str = f" ({formatted})"

            # Add reminders info
            reminders_str = ""
            reminders = task.get("reminders", [])
            if reminders:
                reminders_str = f" 🔔{len(reminders)}"

            # Add subtasks info
            subtasks_str = ""
            items = task.get("items", [])
            if items:
                completed = sum(1 for i in items if i.get("status") == 1)
                subtasks_str = f" [{completed}/{len(items)}]"

            # Add project name if showing all tasks
            project_info = ""
            if not project_name and "_project_name" in task:
                project_info = f" [{task['_project_name']}]"

            result.append(
                f"{status} {title}{due_date_str}{priority_str}{reminders_str}{subtasks_str}{project_info}"
            )

        return "\n".join(result)
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def get_task(
    task_id: str, project_name: Optional[str] = None, project_id: Optional[str] = None
) -> str:
    """
    Retrieves a single task by its ID.

    Args:
        task_id: The ID of the task to retrieve
        project_name: Name of the project containing the task (provide either this or project_id)
        project_id: ID of the project containing the task (provide either this or project_name)
    """
    try:
        client = await get_client()

        # Resolve project ID
        resolved_project_id = project_id
        if not resolved_project_id and project_name:
            projects = await client.list_projects()
            project = next(
                (p for p in projects if p["name"].lower() == project_name.lower()), None
            )
            if not project:
                available_projects = ", ".join([p["name"] for p in projects])
                return f"Project '{project_name}' not found. Available projects: {available_projects}"
            resolved_project_id = project["id"]

        if not resolved_project_id:
            return "Error: Either project_name or project_id must be provided"

        # Get the task
        task = await client.get_task(resolved_project_id, task_id)

        # Format output
        lines = [
            f"Task: {task.get('title', 'Untitled')}",
            f"ID: {task.get('id')}",
            f"Project ID: {task.get('projectId')}",
        ]

        if task.get("content"):
            lines.append(f"Content: {task.get('content')}")

        priority = task.get("priority", 0)
        priority_map = {0: "None", 1: "Low", 3: "Medium", 5: "High"}
        lines.append(f"Priority: {priority_map.get(priority, 'Unknown')}")

        status = "Completed" if task.get("status") == 2 else "Active"
        lines.append(f"Status: {status}")

        if task.get("startDate"):
            formatted = format_date(task.get("startDate"), include_time=not task.get("isAllDay", True))
            lines.append(f"Start Date: {formatted or task.get('startDate')}")

        if task.get("dueDate"):
            formatted = format_date(task.get("dueDate"), include_time=not task.get("isAllDay", True))
            lines.append(f"Due Date: {formatted or task.get('dueDate')}")

        if task.get("timeZone"):
            lines.append(f"Timezone: {task.get('timeZone')}")

        if task.get("isAllDay") is not None:
            lines.append(f"All Day: {task.get('isAllDay')}")

        if task.get("reminders"):
            lines.append(f"Reminders: {len(task.get('reminders'))} reminder(s)")

        if task.get("items"):
            items = task.get("items")
            completed = sum(1 for i in items if i.get("status") == 1)
            lines.append(f"Subtasks: {completed}/{len(items)} completed")

        return "\n".join(lines)
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def update_task(
    task_title: str,
    project_name: str,
    new_content: Optional[str] = None,
    new_title: Optional[str] = None,
    new_priority: Optional[int] = None,
    new_start_date: Optional[str] = None,
    new_due_date: Optional[str] = None,
    new_time_zone: Optional[str] = None,
    new_all_day: Optional[bool] = None,
    new_reminders: Optional[List[str]] = None,
    new_items: Optional[List[Dict[str, Any]]] = None,
    task_id: Optional[str] = None,
    project_id: Optional[str] = None,
    match_mode: Optional[str] = None,
) -> str:
    """
    Updates an existing task by finding it by title and project name.

    Args:
        task_title: The current title of the task to update
        project_name: Name of the project containing the task
        new_content: New description/content to set (appends to existing if content exists)
        new_title: New title for the task
        new_priority: New priority level (0: None, 1: Low, 3: Medium, 5: High)
        new_start_date: New start date/time (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS),
            local wall-clock time in the task's time zone (or new_time_zone)
        new_due_date: New due date/time (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS), as above
        new_time_zone: New timezone (e.g., 'America/Los_Angeles')
        new_all_day: Whether this is an all-day task (True/False). Default when a
            new date is given: True for plain dates, False if a time is given
        new_reminders: New list of reminder triggers (replaces existing)
        new_items: New list of subtasks (replaces existing)
        task_id: Direct task ID (bypasses title search if provided)
        project_id: Direct project ID (bypasses project name lookup if provided)
        match_mode: Title matching strategy - "exact", "partial", or "fuzzy" (default: partial)
    """
    try:
        client = await get_client()

        # Resolve project ID - use direct ID if provided, otherwise lookup by name
        resolved_project_id = project_id
        if not resolved_project_id:
            projects = await client.list_projects()
            project = next(
                (p for p in projects if p["name"].lower() == project_name.lower()), None
            )

            if not project:
                available_projects = ", ".join([p["name"] for p in projects])
                return f"Project '{project_name}' not found. Available projects: {available_projects}"
            resolved_project_id = project["id"]

        # Resolve task - use direct ID if provided, otherwise search by title
        if task_id:
            # Direct lookup by ID - fetch task data
            task = await client.get_task(resolved_project_id, task_id)
            resolved_task_id = task_id
        else:
            # Search by title using specified match mode
            tasks = await client.list_tasks(resolved_project_id)
            mode: MatchMode = (
                match_mode if match_mode in ("exact", "partial", "fuzzy") else "partial"
            )
            task = find_task_by_title(tasks, task_title, mode)

            if not task:
                available_titles = [t["title"] for t in tasks[:10]]  # Show first 10
                return f"Task '{task_title}' not found in project '{project_name}'. Available tasks: {available_titles}"

            resolved_task_id = task["id"]

        # Build update data using existing task data
        update_data = {
            "id": resolved_task_id,
            "projectId": resolved_project_id,
            "title": new_title if new_title else task.get("title"),
        }

        # Update content (append if exists)
        if new_content:
            existing_content = task.get("content", "")
            if existing_content:
                update_data["content"] = f"{existing_content}\n\n{new_content}"
            else:
                update_data["content"] = new_content

        if new_priority is not None:
            update_data["priority"] = new_priority

        target_zone = new_time_zone or task.get("timeZone")

        if new_start_date:
            update_data["startDate"] = format_date_for_api(new_start_date, target_zone)

        if new_due_date:
            update_data["dueDate"] = format_date_for_api(new_due_date, target_zone)

        if new_time_zone:
            update_data["timeZone"] = new_time_zone

        if new_all_day is None:
            new_all_day = _infer_all_day(new_start_date, new_due_date)
        if new_all_day is not None:
            update_data["isAllDay"] = new_all_day

        if new_reminders is not None:
            update_data["reminders"] = new_reminders

        if new_items is not None:
            update_data["items"] = new_items

        # Preserve other fields
        for field in [
            "status",
            "sortOrder",
            "timeZone",
            "dueDate",
            "priority",
            "startDate",
            "reminders",
            "items",
            "isAllDay",
        ]:
            if field in task and field not in update_data:
                update_data[field] = task[field]

        updated_task = await client.update_task(resolved_task_id, update_data)
        return f"Task updated: {updated_task.get('title')}"
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def add_subtask(task_title: str, project_name: str, subtask_title: str) -> str:
    """
    Adds a subtask to an existing task.

    Args:
        task_title: The title of the parent task
        project_name: Name of the project containing the task
        subtask_title: Title of the new subtask to add
    """
    try:
        client = await get_client()

        # Find project
        projects = await client.list_projects()
        project = next(
            (p for p in projects if p["name"].lower() == project_name.lower()), None
        )

        if not project:
            available_projects = ", ".join([p["name"] for p in projects])
            return f"Project '{project_name}' not found. Available projects: {available_projects}"

        # Get tasks in project
        tasks = await client.list_tasks(project["id"])
        task = next((t for t in tasks if t["title"].lower() == task_title.lower()), None)

        if not task:
            task = next(
                (t for t in tasks if task_title.lower() in t["title"].lower()), None
            )

        if not task:
            available_titles = [t["title"] for t in tasks[:10]]
            return f"Task '{task_title}' not found in project '{project_name}'. Available tasks: {available_titles}"

        task_id = task["id"]

        # Get existing items and add new one
        existing_items = task.get("items", []) or []
        new_item = {"title": subtask_title, "status": 0}
        updated_items = existing_items + [new_item]

        # Build update data
        update_data = {
            "id": task_id,
            "projectId": project["id"],
            "title": task.get("title"),
            "items": updated_items,
        }

        # Preserve other fields
        for field in [
            "status",
            "sortOrder",
            "timeZone",
            "dueDate",
            "priority",
            "startDate",
            "reminders",
            "isAllDay",
            "content",
        ]:
            if field in task:
                update_data[field] = task[field]

        await client.update_task(task_id, update_data)
        return f"Subtask added: '{subtask_title}' to task '{task.get('title')}'"
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def complete_subtask(
    task_title: str, project_name: str, subtask_title: str
) -> str:
    """
    Marks a subtask as complete.

    Args:
        task_title: The title of the parent task
        project_name: Name of the project containing the task
        subtask_title: Title of the subtask to complete
    """
    try:
        client = await get_client()

        # Find project
        projects = await client.list_projects()
        project = next(
            (p for p in projects if p["name"].lower() == project_name.lower()), None
        )

        if not project:
            available_projects = ", ".join([p["name"] for p in projects])
            return f"Project '{project_name}' not found. Available projects: {available_projects}"

        # Get tasks in project
        tasks = await client.list_tasks(project["id"])
        task = next((t for t in tasks if t["title"].lower() == task_title.lower()), None)

        if not task:
            task = next(
                (t for t in tasks if task_title.lower() in t["title"].lower()), None
            )

        if not task:
            available_titles = [t["title"] for t in tasks[:10]]
            return f"Task '{task_title}' not found in project '{project_name}'. Available tasks: {available_titles}"

        task_id = task["id"]

        # Find and update the subtask
        existing_items = task.get("items", []) or []
        subtask_found = False

        for item in existing_items:
            if item.get("title", "").lower() == subtask_title.lower():
                item["status"] = 1  # Mark as complete
                subtask_found = True
                break

        if not subtask_found:
            available_subtasks = [item.get("title", "Untitled") for item in existing_items]
            return f"Subtask '{subtask_title}' not found in task '{task.get('title')}'. Available subtasks: {available_subtasks}"

        # Build update data
        update_data = {
            "id": task_id,
            "projectId": project["id"],
            "title": task.get("title"),
            "items": existing_items,
        }

        # Preserve other fields
        for field in [
            "status",
            "sortOrder",
            "timeZone",
            "dueDate",
            "priority",
            "startDate",
            "reminders",
            "isAllDay",
            "content",
        ]:
            if field in task:
                update_data[field] = task[field]

        await client.update_task(task_id, update_data)
        return f"Subtask completed: '{subtask_title}' in task '{task.get('title')}'"
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def update_completed_task(
    task_id: str,
    project_name: str,
    new_title: Optional[str] = None,
    new_completed_time: Optional[str] = None,
    new_content: Optional[str] = None,
    new_priority: Optional[int] = None,
) -> str:
    """
    Updates an existing completed task (V2 API required).

    This tool allows modifying completed tasks, including their completedTime
    which affects sort order in the TickTick UI.

    Args:
        task_id: The ID of the completed task to update
        project_name: Name of the project containing the task
        new_title: New title for the task (optional)
        new_completed_time: New completion timestamp in format YYYY-MM-DDTHH:MM:SS+0000 (optional)
        new_content: New description/content (optional)
        new_priority: New priority level 0-5 (optional)
    """
    try:
        client = await get_client()

        # Find project ID
        projects = await client.list_projects()
        project = next(
            (p for p in projects if p["name"].lower() == project_name.lower()), None
        )

        if not project:
            available_projects = ", ".join([p["name"] for p in projects])
            return f"Project '{project_name}' not found. Available projects: {available_projects}"

        # Update via V2 API
        result = await client.update_completed_task(
            task_id=task_id,
            project_id=project["id"],
            title=new_title,
            completed_time=new_completed_time,
            content=new_content,
            priority=new_priority,
        )

        if result is None:
            return client.v2_not_configured_message("update completed task")

        return f"Completed task updated: {task_id}"
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def sort_completed_tasks(project_name: str) -> str:
    """
    Sorts completed tasks in a project alphabetically (A-Z) by title.

    This tool adjusts the completedTime timestamps so that tasks appear
    in alphabetical order in TickTick's completed tasks view (which sorts
    by completion time, newest first).

    Requires V2 API credentials (TICKTICK_USERNAME and TICKTICK_PASSWORD).

    Args:
        project_name: Name of the project to sort completed tasks in
    """
    try:
        client = await get_client()

        # Find project ID
        projects = await client.list_projects()
        project = next(
            (p for p in projects if p["name"].lower() == project_name.lower()), None
        )

        if not project:
            available_projects = ", ".join([p["name"] for p in projects])
            return f"Project '{project_name}' not found. Available projects: {available_projects}"

        # Sort via V2 API
        result = await client.sort_completed_tasks(project["id"])

        if result is None:
            return client.v2_not_configured_message("sort completed tasks")

        return f"Sort completed: {result['message']}"
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def complete_task(
    task_title: str,
    project_name: str,
    task_id: Optional[str] = None,
    project_id: Optional[str] = None,
    match_mode: Optional[str] = None,
) -> str:
    """
    Marks a task as complete by finding it by title and project name.

    Args:
        task_title: The title of the task to complete
        project_name: Name of the project containing the task
        task_id: Direct task ID (bypasses title search if provided)
        project_id: Direct project ID (bypasses project name lookup if provided)
        match_mode: Title matching strategy - "exact", "partial", or "fuzzy" (default: partial)
    """
    try:
        client = await get_client()

        # Resolve project ID - use direct ID if provided, otherwise lookup by name
        resolved_project_id = project_id
        if not resolved_project_id:
            projects = await client.list_projects()
            project = next(
                (p for p in projects if p["name"].lower() == project_name.lower()), None
            )

            if not project:
                available_projects = ", ".join([p["name"] for p in projects])
                return f"Project '{project_name}' not found. Available projects: {available_projects}"
            resolved_project_id = project["id"]

        # Resolve task ID - use direct ID if provided, otherwise search by title
        resolved_task_id = task_id
        task_display_name = task_title
        if not resolved_task_id:
            tasks = await client.list_tasks(resolved_project_id)
            mode: MatchMode = (
                match_mode if match_mode in ("exact", "partial", "fuzzy") else "partial"
            )
            task = find_task_by_title(tasks, task_title, mode)

            if not task:
                available_titles = [t["title"] for t in tasks[:10]]
                return f"Task '{task_title}' not found in project '{project_name}'. Available tasks: {available_titles}"

            resolved_task_id = task["id"]
            task_display_name = task["title"]

        # Complete the task
        await client.complete_task(resolved_project_id, resolved_task_id)
        return f"Task completed: {task_display_name or resolved_task_id}"
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def delete_task(
    task_title: str,
    project_name: str,
    task_id: Optional[str] = None,
    project_id: Optional[str] = None,
    match_mode: Optional[str] = None,
) -> str:
    """
    Deletes a task by finding it by title and project name.

    Args:
        task_title: The title of the task to delete
        project_name: Name of the project containing the task
        task_id: Direct task ID (bypasses title search if provided)
        project_id: Direct project ID (bypasses project name lookup if provided)
        match_mode: Title matching strategy - "exact", "partial", or "fuzzy" (default: partial)
    """
    try:
        client = await get_client()

        # Resolve project ID - use direct ID if provided, otherwise lookup by name
        resolved_project_id = project_id
        if not resolved_project_id:
            projects = await client.list_projects()
            project = next(
                (p for p in projects if p["name"].lower() == project_name.lower()), None
            )

            if not project:
                available_projects = ", ".join([p["name"] for p in projects])
                return f"Project '{project_name}' not found. Available projects: {available_projects}"
            resolved_project_id = project["id"]

        # Resolve task ID - use direct ID if provided, otherwise search by title
        resolved_task_id = task_id
        task_display_name = task_title
        if not resolved_task_id:
            tasks = await client.list_tasks(resolved_project_id)
            mode: MatchMode = (
                match_mode if match_mode in ("exact", "partial", "fuzzy") else "partial"
            )
            task = find_task_by_title(tasks, task_title, mode)

            if not task:
                available_titles = [t["title"] for t in tasks[:10]]
                return f"Task '{task_title}' not found in project '{project_name}'. Available tasks: {available_titles}"

            resolved_task_id = task["id"]
            task_display_name = task["title"]

        # Delete the task
        await client.delete_task(resolved_project_id, resolved_task_id)
        return f"Task deleted: {task_display_name or resolved_task_id}"
    except Exception as e:
        return format_api_error(e)


# === GTD Tools (AC-001, AC-002, AC-003, AC-004, AC-005) ===


def _format_task_line(task: Dict[str, Any]) -> str:
    """Format a single task for GTD output."""
    title = task.get("title", "Untitled")
    status = "✓" if task.get("status") == 2 else "○"
    priority = task.get("priority", 0)
    priority_str = ""
    if priority == 5:
        priority_str = " [HIGH]"
    elif priority == 3:
        priority_str = " [MEDIUM]"
    elif priority == 1:
        priority_str = " [LOW]"

    due_date_str = ""
    due_date = task.get("dueDate") or task.get("startDate")
    if due_date:
        is_all_day = task.get("isAllDay", True)
        formatted = format_date(due_date, include_time=not is_all_day)
        if formatted:
            due_date_str = f" ({formatted})"

    project_info = ""
    if "_project_name" in task:
        project_info = f" [{task['_project_name']}]"

    return f"{status} {title}{due_date_str}{priority_str}{project_info}"


@mcp.tool()
async def gtd_get_engaged_tasks() -> str:
    """
    Get tasks that need immediate attention (GTD "Engaged" list).

    Returns tasks that are:
    - High priority (level 5), OR
    - Due today, OR
    - Overdue

    These are tasks you should be working on RIGHT NOW.
    """
    try:
        client = await get_client()
        tasks = await client.list_tasks(None)  # Get all tasks

        if not tasks:
            return "No tasks found."

        engaged = gtd_engaged(tasks)

        if not engaged:
            return "🎯 Engaged Tasks (0)\n\nNo urgent tasks! You're all caught up."

        result = [f"🎯 Engaged Tasks ({len(engaged)})", ""]
        for task in engaged:
            result.append(_format_task_line(task))

        return "\n".join(result)
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def gtd_get_next_tasks() -> str:
    """
    Get tasks for your next work session (GTD "Next" list).

    Returns tasks that are:
    - Medium priority (level 3), OR
    - Due tomorrow

    These are tasks you should tackle after finishing your engaged tasks.
    """
    try:
        client = await get_client()
        tasks = await client.list_tasks(None)  # Get all tasks

        if not tasks:
            return "No tasks found."

        next_tasks = gtd_next(tasks)

        if not next_tasks:
            return "📋 Next Tasks (0)\n\nNo tasks queued for your next session."

        result = [f"📋 Next Tasks ({len(next_tasks)})", ""]
        for task in next_tasks:
            result.append(_format_task_line(task))

        return "\n".join(result)
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def gtd_get_weekly_review() -> str:
    """
    Get a weekly review overview of all tasks (GTD "Weekly Review").

    Returns tasks grouped by urgency:
    - Overdue: Tasks past their due date
    - Today: Tasks due today
    - This Week: Tasks due within the next 7 days
    - No Date: Tasks without any due date

    Use this for your weekly planning session to review and organize tasks.
    """
    try:
        client = await get_client()
        tasks = await client.list_tasks(None)  # Get all tasks

        if not tasks:
            return "No tasks found."

        groups = classify_for_weekly_review(tasks)

        result = ["📊 Weekly Review", ""]

        # Summary
        total = len(groups.overdue) + len(groups.today) + len(groups.this_week) + len(groups.no_date)
        result.append(f"Total active tasks: {total}")
        result.append(f"  • Overdue: {len(groups.overdue)}")
        result.append(f"  • Today: {len(groups.today)}")
        result.append(f"  • This Week: {len(groups.this_week)}")
        result.append(f"  • No Date: {len(groups.no_date)}")
        result.append("")

        # Overdue section
        if groups.overdue:
            result.append(f"🔴 OVERDUE ({len(groups.overdue)})")
            for task in groups.overdue:
                result.append(_format_task_line(task))
            result.append("")

        # Today section
        if groups.today:
            result.append(f"🟡 TODAY ({len(groups.today)})")
            for task in groups.today:
                result.append(_format_task_line(task))
            result.append("")

        # This Week section
        if groups.this_week:
            result.append(f"🟢 THIS WEEK ({len(groups.this_week)})")
            for task in groups.this_week:
                result.append(_format_task_line(task))
            result.append("")

        # No Date section
        if groups.no_date:
            result.append(f"⚪ NO DATE ({len(groups.no_date)})")
            for task in groups.no_date:
                result.append(_format_task_line(task))

        return "\n".join(result)
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def gtd_get_someday_tasks() -> str:
    """
    Get tasks for "someday/maybe" (GTD "Someday" list).

    Returns tasks that:
    - Have no start date AND no due date
    - Are not high priority (engaged) or medium priority (next)

    These are ideas and tasks without time pressure, grouped by project.
    Review periodically to decide if they should become active.
    """
    try:
        client = await get_client()
        tasks = await client.list_tasks(None)  # Get all tasks

        if not tasks:
            return "No tasks found."

        # Filter to someday tasks
        someday_tasks = [t for t in tasks if is_someday(t)]

        if not someday_tasks:
            return "💭 Someday/Maybe (0)\n\nNo someday tasks. All tasks have dates or priorities."

        # Group by project
        by_project: Dict[str, List[Dict[str, Any]]] = {}
        for task in someday_tasks:
            project_name = task.get("_project_name", "Unknown Project")
            if project_name not in by_project:
                by_project[project_name] = []
            by_project[project_name].append(task)

        result = [f"💭 Someday/Maybe ({len(someday_tasks)})", ""]

        for project_name, project_tasks in sorted(by_project.items()):
            result.append(f"📁 {project_name} ({len(project_tasks)})")
            for task in project_tasks:
                result.append(_format_task_line(task))
            result.append("")

        return "\n".join(result)
    except Exception as e:
        return format_api_error(e)


# ========== V2 Tags Tools (AC-008) ==========


@mcp.tool()
async def list_tags() -> str:
    """
    Lists all tags in your TickTick account.

    Returns tags with their names and colors.
    Requires V2 API credentials (TICKTICK_USERNAME and TICKTICK_PASSWORD).
    """
    try:
        client = await get_client()

        # Ensure V2 session is established
        if not await client.ensure_v2_session():
            return client.v2_not_configured_message("tags")

        tags = await client.list_tags()

        if not tags:
            return "No tags found in your TickTick account."

        result = [f"🏷️ Tags ({len(tags)})", ""]

        for tag in tags:
            name = tag.get("name", tag.get("label", "Unknown"))
            color = tag.get("color", "")
            color_info = f" ({color})" if color else ""
            result.append(f"  • {name}{color_info}")

        return "\n".join(result)
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def add_tag(
    task_title: str,
    project_name: str,
    tag_name: str,
    match_mode: Optional[str] = None,
) -> str:
    """
    Adds a tag to an existing task.

    Args:
        task_title: The title of the task to add the tag to
        project_name: Name of the project containing the task
        tag_name: The name of the tag to add
        match_mode: Title matching strategy - "exact", "partial", or "fuzzy" (default: partial)

    Requires V2 API credentials (TICKTICK_USERNAME and TICKTICK_PASSWORD).
    """
    try:
        client = await get_client()

        # Ensure V2 session is established
        if not await client.ensure_v2_session():
            return client.v2_not_configured_message("adding tags")

        # Find the project
        projects = await client.list_projects()
        project = next(
            (p for p in projects if p.get("name", "").lower() == project_name.lower()),
            None,
        )

        if not project:
            return f"Project '{project_name}' not found."

        project_id = project.get("id")

        # Get tasks and find by title
        tasks = await client.list_tasks(project_id)
        mode = match_mode or "partial"
        task = find_task_by_title(tasks, task_title, mode)

        if not task:
            return f"Task '{task_title}' not found in project '{project_name}'."

        # Add tag to task
        success = await client.add_tag_to_task(task, tag_name)

        if success:
            return f"Tag '{tag_name}' added to task '{task.get('title')}'."
        else:
            return f"Failed to add tag '{tag_name}' to task '{task_title}'."

    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def remove_tag(
    task_title: str,
    project_name: str,
    tag_name: str,
    match_mode: Optional[str] = None,
) -> str:
    """
    Removes a tag from an existing task.

    Args:
        task_title: The title of the task to remove the tag from
        project_name: Name of the project containing the task
        tag_name: The name of the tag to remove
        match_mode: Title matching strategy - "exact", "partial", or "fuzzy" (default: partial)

    Requires V2 API credentials (TICKTICK_USERNAME and TICKTICK_PASSWORD).
    """
    try:
        client = await get_client()

        # Ensure V2 session is established
        if not await client.ensure_v2_session():
            return client.v2_not_configured_message("removing tags")

        # Find the project
        projects = await client.list_projects()
        project = next(
            (p for p in projects if p.get("name", "").lower() == project_name.lower()),
            None,
        )

        if not project:
            return f"Project '{project_name}' not found."

        project_id = project.get("id")

        # Get tasks and find by title
        tasks = await client.list_tasks(project_id)
        mode = match_mode or "partial"
        task = find_task_by_title(tasks, task_title, mode)

        if not task:
            return f"Task '{task_title}' not found in project '{project_name}'."

        # Remove tag from task
        success = await client.remove_tag_from_task(task, tag_name)

        if success:
            return f"Tag '{tag_name}' removed from task '{task.get('title')}'."
        else:
            return f"Failed to remove tag '{tag_name}' from task '{task_title}'."

    except Exception as e:
        return format_api_error(e)


# ========== Search Tools (AC-011) ==========


def _match_snippet(task: dict, query: str, width: int = 60) -> Optional[str]:
    """Return a short excerpt around the first match outside the title."""
    query_lower = query.lower()
    texts = [task.get("content") or "", task.get("desc") or ""]
    texts.extend(item.get("title") or "" for item in task.get("items") or [])
    for text in texts:
        pos = text.lower().find(query_lower)
        if pos >= 0:
            start = max(0, pos - width // 2)
            excerpt = " ".join(text[start:start + width + len(query)].split())
            return ("…" if start > 0 else "") + excerpt + "…"
    return None


@mcp.tool()
async def search_tasks(query: str) -> str:
    """
    Search open tasks in all lists, including the Inbox.

    Args:
        query: Search query string (case-insensitive)

    Matches the title, notes (content/description) and checklist items.
    Completed tasks are not searched.
    """
    try:
        client = await get_client()

        tasks = await client.search_tasks(query)

        if not tasks:
            return f"No open tasks found matching '{query}'."

        result = [f"🔍 Search results for '{query}' ({len(tasks)})", ""]

        for task in tasks[:30]:
            title = task.get("title", "Untitled")
            project_name = task.get("_project_name", "Unknown")
            result.append(f"  ○ {title}")
            result.append(f"     📁 {project_name}")
            if query.lower() not in title.lower():
                snippet = _match_snippet(task, query)
                if snippet:
                    result.append(f"     📝 {snippet}")

        if len(tasks) > 30:
            result.append(f"\n  ... and {len(tasks) - 30} more results")

        return "\n".join(result)
    except Exception as e:
        return format_api_error(e)


# ========== V2 Create Project (AC-002) ==========

VALID_VIEW_MODES = {"list", "kanban", "timeline"}


@mcp.tool()
async def create_project(
    name: str,
    color: Optional[str] = None,
    view_mode: Optional[str] = None,
) -> str:
    """
    Create a new project in TickTick.

    Args:
        name: Project name (required)
        color: Optional hex color string (e.g., '#FF6347')
        view_mode: Optional view mode ('list', 'kanban', 'timeline')

    Requires V2 API credentials (TICKTICK_USERNAME and TICKTICK_PASSWORD).
    """
    try:
        client = await get_client()

        # AC-005: Check V2 session availability
        if not await client.ensure_v2_session():
            return client.v2_not_configured_message("project creation")

        # AC-002: Validate view_mode
        if view_mode is not None and view_mode not in VALID_VIEW_MODES:
            return (
                f"Invalid view_mode '{view_mode}'. "
                f"Must be one of: {', '.join(sorted(VALID_VIEW_MODES))}"
            )

        # AC-003: Check for duplicate project name
        projects = await client.list_projects()
        for project in projects:
            if project.get("name", "").lower() == name.lower():
                pid = project.get("id", "")
                pname = project.get("name", "")
                pcolor = project.get("color", "")
                pview = project.get("viewMode", "")
                result = [
                    f"Project already exists: {pname}",
                    f"  ID: {pid}",
                ]
                if pcolor:
                    result.append(f"  Color: {pcolor}")
                if pview:
                    result.append(f"  View: {pview}")
                return "\n".join(result)

        # Create the project
        created = await client.create_project(
            name=name, color=color, view_mode=view_mode
        )

        if not created:
            return "Failed to create project. The V2 API returned no data."

        # AC-004: Return full project details
        pid = created.get("id", "")
        pname = created.get("name", "")
        pcolor = created.get("color", "")
        pview = created.get("viewMode", "")
        ptime = created.get("modifiedTime", "")

        result = [f"Project created: {pname}", f"  ID: {pid}"]
        if pcolor:
            result.append(f"  Color: {pcolor}")
        if pview:
            result.append(f"  View: {pview}")
        if ptime:
            result.append(f"  Created: {ptime}")

        return "\n".join(result)
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def delete_project(
    project_name: str,
) -> str:
    """
    Delete a project from TickTick.

    Args:
        project_name: Name of the project to delete

    Requires V2 API credentials (TICKTICK_USERNAME and TICKTICK_PASSWORD).
    """
    try:
        client = await get_client()

        # AC-010: Check V2 session availability
        if not await client.ensure_v2_session():
            return client.v2_not_configured_message("project deletion")

        # AC-008: Resolve project name to ID
        projects = await client.list_projects()
        target = None
        for project in projects:
            if project.get("name", "").lower() == project_name.lower():
                target = project
                break

        # AC-009: Return error if not found
        if not target:
            return f"Project '{project_name}' not found."

        project_id = target["id"]
        result = await client.delete_project(project_id=project_id)

        if result is None:
            return "Failed to delete project. The V2 API returned no data."

        return f"Project '{project_name}' (ID: {project_id}) has been deleted."
    except Exception as e:
        return format_api_error(e)


# ========== Habits (Open API V1) ==========

VALID_HABIT_TYPES = {"Boolean", "Real"}
HABIT_STATUS_ACTIVE = 0
HABIT_STATUS_ARCHIVED = 1
_REMINDER_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def _validate_reminders(reminders: List[str]) -> Optional[str]:
    """Return an error message if a reminder is not HH:MM, else None."""
    bad = [r for r in reminders if not _REMINDER_RE.match(r)]
    if bad:
        return (
            f"Invalid reminder time(s): {', '.join(bad)}. "
            "Use 24h HH:MM, e.g. '08:00'."
        )
    return None


def _format_habit_line(habit: Dict[str, Any]) -> str:
    """Format a habit as one readable line."""
    parts = [f"- {habit.get('name', '')} (ID: {habit.get('id', '')})"]
    if habit.get("status") == HABIT_STATUS_ARCHIVED:
        parts.append("[archived]")
    if habit.get("type") == "Real":
        parts.append(f"goal {habit.get('goal')} {habit.get('unit', '')}".rstrip())
    if habit.get("repeatRule"):
        parts.append(habit["repeatRule"])
    if habit.get("reminders"):
        parts.append(f"reminders {', '.join(habit['reminders'])}")
    return " | ".join(parts)


async def _resolve_habit(client: Any, habit: str) -> Dict[str, Any]:
    """Find an active habit by ID or name (exact, then unique partial match).

    Archived habits are not in the habit list; they can only be found by ID.

    Raises:
        LookupError: With a readable message if no unique habit matches.
    """
    habits = await client.list_habits()
    for h in habits:
        if h.get("id") == habit:
            return h

    needle = habit.lower()
    exact = [h for h in habits if h.get("name", "").lower() == needle]
    if len(exact) == 1:
        return exact[0]

    partial = [h for h in habits if needle in h.get("name", "").lower()]
    if len(partial) == 1:
        return partial[0]

    if len(exact) > 1 or len(partial) > 1:
        names = ", ".join(h.get("name", "") for h in (exact or partial))
        raise LookupError(f"Habit '{habit}' is ambiguous. Matches: {names}")

    # Not in the active list: try it as an ID (archived habits)
    if re.fullmatch(r"[0-9a-f]{24}", habit):
        try:
            return await client.get_habit(habit)
        except Exception:
            pass

    available = ", ".join(h.get("name", "") for h in habits) or "none"
    raise LookupError(f"Habit '{habit}' not found. Active habits: {available}")


@mcp.tool()
async def list_habits() -> str:
    """Lists all active TickTick habits (archived habits are not included)."""
    try:
        client = await get_client()
        habits = await client.list_habits()
        if not habits:
            return "No habits found."
        return "\n".join(_format_habit_line(h) for h in habits)
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def get_habit(habit: str) -> str:
    """
    Shows the details of one habit.

    Args:
        habit: Habit name (exact or unique partial match) or habit ID.
            Archived habits can only be found by ID.
    """
    try:
        client = await get_client()
        h = await _resolve_habit(client, habit)
        lines = [
            f"Habit: {h.get('name', '')}",
            f"  ID: {h.get('id', '')}",
            f"  Status: {'archived' if h.get('status') == HABIT_STATUS_ARCHIVED else 'active'}",
            f"  Type: {h.get('type', '')} (goal {h.get('goal')} {h.get('unit', '')}, step {h.get('step')})",
            f"  Repeat: {h.get('repeatRule', '')}",
            f"  Reminders: {', '.join(h.get('reminders') or []) or 'none'}",
            f"  Total check-ins: {h.get('totalCheckIns', 0)}",
        ]
        if h.get("encouragement"):
            lines.append(f"  Encouragement: {h['encouragement']}")
        if h.get("targetStartDate"):
            lines.append(f"  Start: {stamp_to_date(h['targetStartDate'])}")
        return "\n".join(lines)
    except LookupError as e:
        return str(e)
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def create_habit(
    name: str,
    repeat_rule: str = "RRULE:FREQ=DAILY;INTERVAL=1",
    reminders: Optional[List[str]] = None,
    habit_type: str = "Boolean",
    goal: float = 1.0,
    step: float = 1.0,
    unit: str = "Count",
    color: Optional[str] = None,
    encouragement: Optional[str] = None,
) -> str:
    """
    Creates a habit in TickTick.

    Args:
        name: Habit name
        repeat_rule: RRULE (default daily). Examples:
            'RRULE:FREQ=DAILY;INTERVAL=1',
            'RRULE:FREQ=WEEKLY;INTERVAL=1;BYDAY=MO,WE,FR'
        reminders: Reminder times in 24h local time, e.g. ['08:00', '20:30']
        habit_type: 'Boolean' (done / not done) or 'Real' (amount, e.g. 10 minutes)
        goal: Daily goal (1 for Boolean; amount for Real, e.g. 10)
        step: Amount added per quick check-in in the app (Real habits)
        unit: Unit of the goal (e.g. 'Count', 'Minute', 'Glass')
        color: Optional hex color (e.g. '#4D8CF5')
        encouragement: Optional motivational text shown in the app
    """
    try:
        if habit_type not in VALID_HABIT_TYPES:
            return (
                f"Invalid habit_type '{habit_type}'. "
                f"Must be one of: {', '.join(sorted(VALID_HABIT_TYPES))}"
            )
        if reminders:
            error = _validate_reminders(reminders)
            if error:
                return error

        client = await get_client()

        for h in await client.list_habits():
            if h.get("name", "").lower() == name.lower():
                return f"Habit already exists: {h.get('name')} (ID: {h.get('id')})"

        habit_data: Dict[str, Any] = {
            "name": name,
            "type": habit_type,
            "goal": goal,
            "step": step,
            "unit": unit,
            "repeatRule": repeat_rule,
            "reminders": reminders or [],
        }
        if color:
            habit_data["color"] = color
        if encouragement:
            habit_data["encouragement"] = encouragement

        created = await client.create_habit(habit_data)
        return f"Habit created: {created.get('name')} (ID: {created.get('id')})"
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def update_habit(
    habit: str,
    name: Optional[str] = None,
    repeat_rule: Optional[str] = None,
    reminders: Optional[List[str]] = None,
    goal: Optional[float] = None,
    step: Optional[float] = None,
    unit: Optional[str] = None,
    color: Optional[str] = None,
    encouragement: Optional[str] = None,
) -> str:
    """
    Updates a habit. Only the given fields change.

    Args:
        habit: Habit name (exact or unique partial match) or habit ID
        name: New name
        repeat_rule: New RRULE (e.g. 'RRULE:FREQ=DAILY;INTERVAL=1')
        reminders: New reminder times in 24h local time (replaces all);
            [] removes all reminders
        goal: New daily goal
        step: New step for quick check-ins
        unit: New unit
        color: New hex color
        encouragement: New motivational text

    Note: a changed reminder time may only reach the phone app after it syncs.
    """
    try:
        if reminders:
            error = _validate_reminders(reminders)
            if error:
                return error

        changes: Dict[str, Any] = {}
        if name is not None:
            changes["name"] = name
        if repeat_rule is not None:
            changes["repeatRule"] = repeat_rule
        if reminders is not None:
            changes["reminders"] = reminders
        if goal is not None:
            changes["goal"] = goal
        if step is not None:
            changes["step"] = step
        if unit is not None:
            changes["unit"] = unit
        if color is not None:
            changes["color"] = color
        if encouragement is not None:
            changes["encouragement"] = encouragement

        if not changes:
            return "Nothing to update: no fields given."

        client = await get_client()
        h = await _resolve_habit(client, habit)
        updated = await client.update_habit(h["id"], changes)
        return (
            f"Habit updated: {updated.get('name', h.get('name'))} "
            f"(ID: {h['id']}); changed: {', '.join(sorted(changes))}"
        )
    except LookupError as e:
        return str(e)
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def archive_habit(habit: str, archived: bool = True) -> str:
    """
    Archives a habit (or restores it with archived=False).

    The Open API has no delete for habits; archiving hides the habit from
    the habit list while keeping its history. Archived habits can only be
    addressed by ID.

    Args:
        habit: Habit name (exact or unique partial match) or habit ID
        archived: True to archive, False to restore
    """
    try:
        client = await get_client()
        h = await _resolve_habit(client, habit)
        status = HABIT_STATUS_ARCHIVED if archived else HABIT_STATUS_ACTIVE
        await client.update_habit(h["id"], {"status": status})
        action = "archived" if archived else "restored"
        return f"Habit {action}: {h.get('name')} (ID: {h['id']})"
    except LookupError as e:
        return str(e)
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def checkin_habit(
    habit: str,
    date: Optional[str] = None,
    value: Optional[float] = None,
) -> str:
    """
    Checks in a habit for one day (creates or overwrites that day's check-in).

    Args:
        habit: Habit name (exact or unique partial match) or habit ID
        date: Day as YYYY-MM-DD (default: today, local time)
        value: Amount for that day. Default: the habit's goal, i.e. done.
            For Real habits pass the amount (e.g. 5 of a 10-minute goal).
    """
    try:
        try:
            stamp = date_to_stamp(date)
        except ValueError:
            return f"Invalid date '{date}'. Use YYYY-MM-DD."

        client = await get_client()
        h = await _resolve_habit(client, habit)
        goal = h.get("goal") or 1.0
        amount = goal if value is None else value
        await client.checkin_habit(h["id"], stamp, value=amount, goal=goal)
        return (
            f"Checked in: {h.get('name')} on {stamp_to_date(stamp)} "
            f"({amount:g}/{goal:g} {h.get('unit', '')})".rstrip()
        )
    except LookupError as e:
        return str(e)
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def get_habit_checkins(
    habits: Optional[List[str]] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
) -> str:
    """
    Shows check-ins of habits in a date range.

    Args:
        habits: Habit names or IDs (default: all active habits)
        from_date: Start day YYYY-MM-DD (default: 6 days before to_date)
        to_date: End day YYYY-MM-DD (default: today, local time)
    """
    try:
        try:
            end = date_to_stamp(to_date)
            if from_date is None:
                end_day = date_type.fromisoformat(stamp_to_date(end))
                start = date_to_stamp((end_day - timedelta(days=6)).isoformat())
            else:
                start = date_to_stamp(from_date)
        except ValueError:
            return "Invalid date. Use YYYY-MM-DD."
        if start > end:
            return "from_date must not be after to_date."

        client = await get_client()
        if habits:
            selected = [await _resolve_habit(client, name) for name in habits]
        else:
            selected = await client.list_habits()
        if not selected:
            return "No habits found."

        by_id = {h["id"]: h for h in selected}
        result = await client.get_habit_checkins(list(by_id), start, end)
        checkins_by_id: Dict[str, List[Dict[str, Any]]] = {}
        for entry in result or []:
            checkins_by_id.setdefault(entry.get("habitId"), []).extend(
                entry.get("checkins") or []
            )

        lines = [f"Check-ins {stamp_to_date(start)} to {stamp_to_date(end)}:"]
        for hid, h in by_id.items():
            entries = sorted(checkins_by_id.get(hid, []), key=lambda c: c.get("stamp", 0))
            if not entries:
                lines.append(f"- {h.get('name')}: none")
                continue
            days = ", ".join(
                f"{stamp_to_date(c['stamp'])} ({c.get('value', 0):g}/{c.get('goal', 1):g})"
                for c in entries
            )
            lines.append(f"- {h.get('name')}: {days}")
        return "\n".join(lines)
    except LookupError as e:
        return str(e)
    except Exception as e:
        return format_api_error(e)


def main():
    mcp.run()


if __name__ == "__main__":
    main()

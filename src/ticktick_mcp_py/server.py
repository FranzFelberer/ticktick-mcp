from typing import Optional, List, Dict, Any, Literal, Callable, TypeVar
from datetime import datetime
import time
from mcp.server.fastmcp import FastMCP
from ticktick.oauth2 import OAuth2
import requests

from ticktick_mcp_py.config import get_credentials, get_token_cache_path

# Type alias for match modes
MatchMode = Literal["exact", "partial", "fuzzy"]

# Type variable for retry decorator
T = TypeVar("T")

# Retry configuration
MAX_RETRIES = 3
RETRY_DELAY = 1.0  # seconds
RETRY_BACKOFF = 2.0  # exponential backoff multiplier


def call_with_retry(func: Callable[..., T], *args, **kwargs) -> T:
    """Call a function with retry logic for transient failures.

    Retries on ConnectionError and Timeout with exponential backoff.
    Does not retry on HTTPError (4xx, 5xx) as those are not transient.

    Args:
        func: The function to call
        *args: Positional arguments to pass to the function
        **kwargs: Keyword arguments to pass to the function

    Returns:
        The return value of the function

    Raises:
        The last exception if all retries are exhausted
    """
    last_exception = None
    delay = RETRY_DELAY

    for attempt in range(MAX_RETRIES):
        try:
            return func(*args, **kwargs)
        except (
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout,
        ) as e:
            last_exception = e
            if attempt < MAX_RETRIES - 1:
                time.sleep(delay)
                delay *= RETRY_BACKOFF
        except requests.exceptions.HTTPError:
            # Don't retry HTTP errors (4xx, 5xx) - they're not transient
            raise

    # All retries exhausted
    raise last_exception


def format_api_error(error: Exception) -> str:
    """Format an API error into a user-friendly message with suggestions."""
    if isinstance(error, requests.exceptions.ConnectionError):
        return (
            "Error: Connection failed. Please check your network connection "
            "and try again. If the problem persists, the TickTick service may be temporarily unavailable."
        )
    elif isinstance(error, requests.exceptions.Timeout):
        return (
            "Error: Request timed out. The TickTick server took too long to respond. "
            "Please try again in a few moments."
        )
    elif isinstance(error, requests.exceptions.HTTPError):
        status_code = ""
        if hasattr(error, "response") and error.response is not None:
            status_code = f" (Status: {error.response.status_code})"
        return (
            f"Error: API request failed{status_code}. "
            "Please check that your authentication is valid and try again."
        )
    else:
        return f"Error: An unexpected error occurred: {str(error)}. Please try again."


def format_date(date_str: Optional[str], include_time: bool = False) -> Optional[str]:
    """Format a TickTick date string to a readable format.

    Args:
        date_str: ISO format date string from TickTick API
        include_time: If True, include time in output for non-midnight times

    Returns:
        Formatted date string or None
    """
    if not date_str:
        return None
    try:
        # Parse ISO format: 2026-02-13T00:00:00.000+0000
        dt = datetime.fromisoformat(
            date_str.replace("+0000", "+00:00").replace(".000", "")
        )
        if include_time and (dt.hour != 0 or dt.minute != 0):
            return dt.strftime("%a %d %b %y %H:%M")
        return dt.strftime("%a %d %b %y")
    except (ValueError, AttributeError):
        return None


def format_date_for_api(date_str: str) -> str:
    """Convert date string to TickTick API format.

    Accepts:
    - YYYY-MM-DD (date only, will add T00:00:00+0000)
    - YYYY-MM-DDTHH:MM:SS (datetime, will add +0000)

    Returns: ISO format string for TickTick API
    """
    if "T" in date_str:
        # Already has time component
        if "+" not in date_str and "-" not in date_str[10:]:
            # No timezone, add UTC
            return f"{date_str}+0000"
        return date_str
    else:
        # Date only, add midnight time
        return f"{date_str}T00:00:00+0000"


def levenshtein_distance(s1: str, s2: str) -> int:
    """Calculate the Levenshtein (edit) distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)

    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def find_task_by_title(
    tasks: List[Dict[str, Any]],
    search_title: str,
    match_mode: MatchMode = "partial",
) -> Optional[Dict[str, Any]]:
    """Find a task by title using the specified match mode.

    Args:
        tasks: List of task dictionaries
        search_title: Title to search for
        match_mode: Matching strategy - "exact", "partial", or "fuzzy"

    Returns:
        Matching task dict or None
    """
    search_lower = search_title.lower()

    if match_mode == "exact":
        # Exact match only (case-insensitive)
        return next(
            (t for t in tasks if t["title"].lower() == search_lower),
            None,
        )
    elif match_mode == "partial":
        # First try exact match, then partial (contains)
        task = next(
            (t for t in tasks if t["title"].lower() == search_lower),
            None,
        )
        if not task:
            task = next(
                (t for t in tasks if search_lower in t["title"].lower()),
                None,
            )
        return task
    elif match_mode == "fuzzy":
        # First try exact, then partial, then fuzzy
        task = next(
            (t for t in tasks if t["title"].lower() == search_lower),
            None,
        )
        if task:
            return task

        task = next(
            (t for t in tasks if search_lower in t["title"].lower()),
            None,
        )
        if task:
            return task

        # Fuzzy match using Levenshtein distance
        # Allow up to 30% edit distance relative to search term length
        max_distance = max(2, len(search_title) // 3)
        best_match = None
        best_distance = float("inf")

        for t in tasks:
            distance = levenshtein_distance(search_lower, t["title"].lower())
            if distance <= max_distance and distance < best_distance:
                best_match = t
                best_distance = distance

        return best_match
    else:
        # Default to partial for backward compatibility
        return find_task_by_title(tasks, search_title, "partial")


# Initialize FastMCP
mcp = FastMCP("TickTick-Py")


class TickTickOpenAPIClient:
    """Simple client for TickTick Open API using OAuth2 token."""

    BASE_URL = "https://api.ticktick.com/open/v1"

    def __init__(self, access_token: str):
        self.access_token = access_token
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
        }

    def list_projects(self):
        """Get all projects."""
        response = requests.get(f"{self.BASE_URL}/project", headers=self.headers)
        response.raise_for_status()
        return response.json()

    def create_task(self, task_data: dict):
        """Create a new task."""
        response = requests.post(
            f"{self.BASE_URL}/task", headers=self.headers, json=task_data
        )
        response.raise_for_status()
        return response.json()

    def update_task(self, task_id: str, task_data: dict):
        """Update an existing task."""
        response = requests.post(
            f"{self.BASE_URL}/task/{task_id}", headers=self.headers, json=task_data
        )
        response.raise_for_status()
        return response.json()

    def complete_task(self, project_id: str, task_id: str):
        """Mark a task as complete."""
        response = requests.post(
            f"{self.BASE_URL}/project/{project_id}/task/{task_id}/complete",
            headers=self.headers,
        )
        response.raise_for_status()
        return response.json() if response.text else {}

    def delete_task(self, project_id: str, task_id: str):
        """Delete a task."""
        response = requests.delete(
            f"{self.BASE_URL}/project/{project_id}/task/{task_id}", headers=self.headers
        )
        response.raise_for_status()
        return response.json() if response.text else {}

    def get_task(self, project_id: str, task_id: str):
        """Get a single task by project ID and task ID."""
        response = requests.get(
            f"{self.BASE_URL}/project/{project_id}/task/{task_id}", headers=self.headers
        )
        response.raise_for_status()
        return response.json()

    def list_tasks(self, project_id: Optional[str] = None):
        """Get all tasks, optionally filtered by project."""
        if project_id:
            # Get tasks for a specific project
            url = f"{self.BASE_URL}/project/{project_id}/data"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            return data.get("tasks", [])
        else:
            # Get tasks from all projects
            projects = self.list_projects()
            all_tasks = []
            for project in projects:
                url = f"{self.BASE_URL}/project/{project['id']}/data"
                response = requests.get(url, headers=self.headers)
                response.raise_for_status()
                data = response.json()
                tasks = data.get("tasks", [])
                # Add project name to each task for context
                for task in tasks:
                    task["_project_name"] = project["name"]
                all_tasks.extend(tasks)
            return all_tasks


def get_client():
    """Initialize the TickTick client using OAuth token."""
    client_id, client_secret = get_credentials()
    token_cache_path = get_token_cache_path()

    # Initialize OAuth2 manager to load token from cache
    auth_client = OAuth2(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri="http://localhost:8080",
        cache_path=token_cache_path,
    )

    if not auth_client.access_token_info:
        raise ValueError(
            f"No OAuth token found at {token_cache_path}. Please authenticate first."
        )

    access_token = auth_client.access_token_info["access_token"]

    return TickTickOpenAPIClient(access_token)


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
        start_date: Start date/time (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
        due_date: Due date/time (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
        time_zone: Timezone (e.g., 'America/Los_Angeles', 'Europe/London')
        all_day: Whether this is an all-day task (True/False)
        repeat: Recurrence rule (e.g., 'RRULE:FREQ=MONTHLY;INTERVAL=3' for every 3 months)
        reminders: List of reminder triggers (e.g., ['TRIGGER:PT0S', 'TRIGGER:P0DT1H0M0S'])
        items: List of subtasks (e.g., [{'title': 'Subtask 1'}, {'title': 'Subtask 2', 'status': 0}])
    """
    client = get_client()

    # Find project ID
    projects = client.list_projects()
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
        task_data["startDate"] = format_date_for_api(start_date)

    if due_date:
        task_data["dueDate"] = format_date_for_api(due_date)

    if time_zone:
        task_data["timeZone"] = time_zone

    if all_day is not None:
        task_data["isAllDay"] = all_day

    if repeat:
        task_data["repeatFlag"] = repeat

    if reminders:
        task_data["reminders"] = reminders

    if items:
        task_data["items"] = items

    created_task = client.create_task(task_data)
    return f"Task created: {created_task.get('title')} (ID: {created_task.get('id')})"


@mcp.tool()
async def list_projects() -> str:
    """Lists all TickTick projects."""
    try:
        client = get_client()
        projects = call_with_retry(client.list_projects)
        return "\n".join([f"- {p['name']} (ID: {p['id']})" for p in projects])
    except Exception as e:
        return format_api_error(e)


@mcp.tool()
async def list_tasks(project_name: Optional[str] = None) -> str:
    """
    Lists all tasks, optionally filtered by project name.

    Args:
        project_name: Optional name of project to filter tasks by. If not provided, returns all tasks.
    """
    try:
        client = get_client()

        # If project name is provided, find the project ID
        project_id = None
        if project_name:
            projects = call_with_retry(client.list_projects)
            project = next(
                (p for p in projects if p["name"].lower() == project_name.lower()), None
            )

            if not project:
                available_projects = ", ".join([p["name"] for p in projects])
                return f"Project '{project_name}' not found. Available projects: {available_projects}"

            project_id = project["id"]

        # Get tasks
        tasks = call_with_retry(client.list_tasks, project_id)

        if not tasks:
            if project_name:
                return f"No tasks found in project '{project_name}'"
            else:
                return "No tasks found"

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
    client = get_client()

    # Resolve project ID
    resolved_project_id = project_id
    if not resolved_project_id and project_name:
        projects = client.list_projects()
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
    task = client.get_task(resolved_project_id, task_id)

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
        formatted = format_date(task.get("startDate"))
        lines.append(f"Start Date: {formatted or task.get('startDate')}")

    if task.get("dueDate"):
        formatted = format_date(task.get("dueDate"))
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
        new_start_date: New start date/time (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
        new_due_date: New due date/time (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
        new_time_zone: New timezone (e.g., 'America/Los_Angeles')
        new_all_day: Whether this is an all-day task (True/False)
        new_reminders: New list of reminder triggers (replaces existing)
        new_items: New list of subtasks (replaces existing)
        task_id: Direct task ID (bypasses title search if provided)
        project_id: Direct project ID (bypasses project name lookup if provided)
        match_mode: Title matching strategy - "exact", "partial", or "fuzzy" (default: partial)
    """
    client = get_client()

    # Resolve project ID - use direct ID if provided, otherwise lookup by name
    resolved_project_id = project_id
    if not resolved_project_id:
        projects = client.list_projects()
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
        task = client.get_task(resolved_project_id, task_id)
        resolved_task_id = task_id
    else:
        # Search by title using specified match mode
        tasks = client.list_tasks(resolved_project_id)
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

    if new_start_date:
        update_data["startDate"] = format_date_for_api(new_start_date)

    if new_due_date:
        update_data["dueDate"] = format_date_for_api(new_due_date)

    if new_time_zone:
        update_data["timeZone"] = new_time_zone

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

    updated_task = client.update_task(resolved_task_id, update_data)
    return f"Task updated: {updated_task.get('title')}"


@mcp.tool()
async def add_subtask(task_title: str, project_name: str, subtask_title: str) -> str:
    """
    Adds a subtask to an existing task.

    Args:
        task_title: The title of the parent task
        project_name: Name of the project containing the task
        subtask_title: Title of the new subtask to add
    """
    client = get_client()

    # Find project
    projects = client.list_projects()
    project = next(
        (p for p in projects if p["name"].lower() == project_name.lower()), None
    )

    if not project:
        available_projects = ", ".join([p["name"] for p in projects])
        return f"Project '{project_name}' not found. Available projects: {available_projects}"

    # Get tasks in project
    tasks = client.list_tasks(project["id"])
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

    client.update_task(task_id, update_data)
    return f"Subtask added: '{subtask_title}' to task '{task.get('title')}'"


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
    client = get_client()

    # Find project
    projects = client.list_projects()
    project = next(
        (p for p in projects if p["name"].lower() == project_name.lower()), None
    )

    if not project:
        available_projects = ", ".join([p["name"] for p in projects])
        return f"Project '{project_name}' not found. Available projects: {available_projects}"

    # Get tasks in project
    tasks = client.list_tasks(project["id"])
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

    client.update_task(task_id, update_data)
    return f"Subtask completed: '{subtask_title}' in task '{task.get('title')}'"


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
    client = get_client()

    # Resolve project ID - use direct ID if provided, otherwise lookup by name
    resolved_project_id = project_id
    if not resolved_project_id:
        projects = client.list_projects()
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
        tasks = client.list_tasks(resolved_project_id)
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
    client.complete_task(resolved_project_id, resolved_task_id)
    return f"Task completed: {task_display_name or resolved_task_id}"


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
    client = get_client()

    # Resolve project ID - use direct ID if provided, otherwise lookup by name
    resolved_project_id = project_id
    if not resolved_project_id:
        projects = client.list_projects()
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
        tasks = client.list_tasks(resolved_project_id)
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
    client.delete_task(resolved_project_id, resolved_task_id)
    return f"Task deleted: {task_display_name or resolved_task_id}"


def main():
    mcp.run()


if __name__ == "__main__":
    main()

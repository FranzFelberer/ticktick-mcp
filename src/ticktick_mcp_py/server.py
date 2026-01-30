import os
import asyncio
from typing import Optional
from mcp.server.fastmcp import FastMCP
from ticktick.oauth2 import OAuth2
from dotenv import load_dotenv
import requests
from datetime import datetime

# Load environment variables
load_dotenv()

# Initialize FastMCP
mcp = FastMCP("TickTick-Py")

class TickTickOpenAPIClient:
    """Simple client for TickTick Open API using OAuth2 token."""

    BASE_URL = "https://api.ticktick.com/open/v1"

    def __init__(self, access_token: str):
        self.access_token = access_token
        self.headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }

    def list_projects(self):
        """Get all projects."""
        response = requests.get(f"{self.BASE_URL}/project", headers=self.headers)
        response.raise_for_status()
        return response.json()

    def create_task(self, task_data: dict):
        """Create a new task."""
        response = requests.post(f"{self.BASE_URL}/task", headers=self.headers, json=task_data)
        response.raise_for_status()
        return response.json()

    def update_task(self, task_id: str, task_data: dict):
        """Update an existing task."""
        response = requests.post(f"{self.BASE_URL}/task/{task_id}", headers=self.headers, json=task_data)
        response.raise_for_status()
        return response.json()

    def complete_task(self, project_id: str, task_id: str):
        """Mark a task as complete."""
        response = requests.post(
            f"{self.BASE_URL}/project/{project_id}/task/{task_id}/complete",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json() if response.text else {}

    def delete_task(self, project_id: str, task_id: str):
        """Delete a task."""
        response = requests.delete(
            f"{self.BASE_URL}/project/{project_id}/task/{task_id}",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json() if response.text else {}

    def list_tasks(self, project_id: Optional[str] = None):
        """Get all tasks, optionally filtered by project."""
        if project_id:
            # Get tasks for a specific project
            url = f"{self.BASE_URL}/project/{project_id}/data"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            return data.get('tasks', [])
        else:
            # Get tasks from all projects
            projects = self.list_projects()
            all_tasks = []
            for project in projects:
                url = f"{self.BASE_URL}/project/{project['id']}/data"
                response = requests.get(url, headers=self.headers)
                response.raise_for_status()
                data = response.json()
                tasks = data.get('tasks', [])
                # Add project name to each task for context
                for task in tasks:
                    task['_project_name'] = project['name']
                all_tasks.extend(tasks)
            return all_tasks

def get_client():
    """Initialize the TickTick client using OAuth token."""
    client_id = os.getenv("TICKTICK_CLIENT_ID")
    client_secret = os.getenv("TICKTICK_CLIENT_SECRET")

    if not (client_id and client_secret):
         raise ValueError("Missing TickTick credentials (CLIENT_ID, CLIENT_SECRET) in .env file.")

    # Get absolute path to token cache file (in same directory as this file)
    current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    token_cache_path = os.path.join(current_dir, '.token-oauth')

    # Initialize OAuth2 manager to load token from cache
    auth_client = OAuth2(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri="http://localhost:8080",
        cache_path=token_cache_path
    )

    if not auth_client.access_token_info:
        raise ValueError(f"No OAuth token found at {token_cache_path}. Please authenticate first.")

    access_token = auth_client.access_token_info['access_token']

    return TickTickOpenAPIClient(access_token)

@mcp.tool()
async def create_task(
    title: str,
    project_name: str = "Inbox",
    content: Optional[str] = None,
    priority: int = 0,
    due_date: Optional[str] = None,
    repeat: Optional[str] = None
) -> str:
    """
    Creates a task in TickTick.

    Args:
        title: The title of the task
        project_name: Name of the project (default: Inbox)
        content: Description of the task
        priority: Priority level (0: None, 1: Low, 3: Medium, 5: High)
        due_date: Due date in format YYYY-MM-DD
        repeat: Recurrence rule (e.g., 'RRULE:FREQ=MONTHLY;INTERVAL=3' for every 3 months)
    """
    client = get_client()

    # Find project ID
    projects = client.list_projects()
    project = next((p for p in projects if p['name'].lower() == project_name.lower()), None)

    if not project:
        available_projects = ", ".join([p['name'] for p in projects])
        return f"Project '{project_name}' not found. Available projects: {available_projects}"

    # Build task data according to Open API spec
    task_data = {
        "title": title,
        "projectId": project['id']
    }

    if content:
        task_data["content"] = content

    if priority:
        task_data["priority"] = priority

    if due_date:
        # Convert YYYY-MM-DD to ISO timestamp
        task_data["startDate"] = f"{due_date}T00:00:00+0000"

    if repeat:
        task_data["repeatFlag"] = repeat

    created_task = client.create_task(task_data)
    return f"Task created: {created_task.get('title')} (ID: {created_task.get('id')})"

@mcp.tool()
async def list_projects() -> str:
    """Lists all TickTick projects."""
    client = get_client()
    projects = client.list_projects()
    return "\n".join([f"- {p['name']} (ID: {p['id']})" for p in projects])

@mcp.tool()
async def list_tasks(project_name: Optional[str] = None) -> str:
    """
    Lists all tasks, optionally filtered by project name.

    Args:
        project_name: Optional name of project to filter tasks by. If not provided, returns all tasks.
    """
    client = get_client()

    # If project name is provided, find the project ID
    project_id = None
    if project_name:
        projects = client.list_projects()
        project = next((p for p in projects if p['name'].lower() == project_name.lower()), None)

        if not project:
            available_projects = ", ".join([p['name'] for p in projects])
            return f"Project '{project_name}' not found. Available projects: {available_projects}"

        project_id = project['id']

    # Get tasks
    tasks = client.list_tasks(project_id)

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
        title = task.get('title', 'Untitled')
        task_id = task.get('id', 'N/A')
        status = "✓" if task.get('status') == 2 else "○"
        priority = task.get('priority', 0)
        priority_str = ""
        if priority == 5:
            priority_str = " [HIGH]"
        elif priority == 3:
            priority_str = " [MEDIUM]"
        elif priority == 1:
            priority_str = " [LOW]"

        # Add project name if showing all tasks
        project_info = ""
        if not project_name and '_project_name' in task:
            project_info = f" [{task['_project_name']}]"

        result.append(f"{status} {title}{priority_str}{project_info}")

    return "\n".join(result)

@mcp.tool()
async def update_task(
    task_title: str,
    project_name: str,
    new_content: Optional[str] = None,
    new_title: Optional[str] = None,
    new_priority: Optional[int] = None,
    new_due_date: Optional[str] = None
) -> str:
    """
    Updates an existing task by finding it by title and project name.

    Args:
        task_title: The current title of the task to update
        project_name: Name of the project containing the task
        new_content: New description/content to set (appends to existing if content exists)
        new_title: New title for the task
        new_priority: New priority level (0: None, 1: Low, 3: Medium, 5: High)
        new_due_date: New due date in format YYYY-MM-DD
    """
    client = get_client()

    # Find project
    projects = client.list_projects()
    project = next((p for p in projects if p['name'].lower() == project_name.lower()), None)

    if not project:
        available_projects = ", ".join([p['name'] for p in projects])
        return f"Project '{project_name}' not found. Available projects: {available_projects}"

    # Get tasks in project
    tasks = client.list_tasks(project['id'])
    task = next((t for t in tasks if t['title'].lower() == task_title.lower()), None)

    if not task:
        return f"Task '{task_title}' not found in project '{project_name}'"

    task_id = task['id']

    # Build update data using existing task data
    update_data = {
        "id": task_id,
        "projectId": project['id'],
        "title": new_title if new_title else task.get('title')
    }

    # Update content (append if exists)
    if new_content:
        existing_content = task.get('content', '')
        if existing_content:
            update_data['content'] = f"{existing_content}\n\n{new_content}"
        else:
            update_data['content'] = new_content

    if new_priority is not None:
        update_data['priority'] = new_priority

    if new_due_date:
        update_data['startDate'] = f"{new_due_date}T00:00:00+0000"

    # Preserve other fields
    for field in ['status', 'sortOrder', 'timeZone', 'dueDate', 'priority', 'startDate']:
        if field in task and field not in update_data:
            update_data[field] = task[field]

    updated_task = client.update_task(task_id, update_data)
    return f"Task updated: {updated_task.get('title')}"

@mcp.tool()
async def complete_task(
    task_title: str,
    project_name: str
) -> str:
    """
    Marks a task as complete by finding it by title and project name.

    Args:
        task_title: The title of the task to complete
        project_name: Name of the project containing the task
    """
    client = get_client()

    # Find project
    projects = client.list_projects()
    project = next((p for p in projects if p['name'].lower() == project_name.lower()), None)

    if not project:
        available_projects = ", ".join([p['name'] for p in projects])
        return f"Project '{project_name}' not found. Available projects: {available_projects}"

    # Get tasks in project
    tasks = client.list_tasks(project['id'])
    task = next((t for t in tasks if t['title'].lower() == task_title.lower()), None)

    if not task:
        return f"Task '{task_title}' not found in project '{project_name}'"

    task_id = task['id']
    project_id = project['id']

    # Complete the task
    client.complete_task(project_id, task_id)
    return f"Task completed: {task_title}"

@mcp.tool()
async def delete_task(
    task_title: str,
    project_name: str
) -> str:
    """
    Deletes a task by finding it by title and project name.

    Args:
        task_title: The title of the task to delete
        project_name: Name of the project containing the task
    """
    client = get_client()

    # Find project
    projects = client.list_projects()
    project = next((p for p in projects if p['name'].lower() == project_name.lower()), None)

    if not project:
        available_projects = ", ".join([p['name'] for p in projects])
        return f"Project '{project_name}' not found. Available projects: {available_projects}"

    # Get tasks in project
    tasks = client.list_tasks(project['id'])
    task = next((t for t in tasks if t['title'].lower() == task_title.lower()), None)

    if not task:
        return f"Task '{task_title}' not found in project '{project_name}'"

    task_id = task['id']
    project_id = project['id']

    # Delete the task
    client.delete_task(project_id, task_id)
    return f"Task deleted: {task_title}"

def main():
    mcp.run()

if __name__ == "__main__":
    main()

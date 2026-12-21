"""Async HTTP client for TickTick API (AC-001, AC-002, AC-003).

This module provides:
- AsyncTickTickClient: Async HTTP client using httpx
- get_client(): Singleton factory for client instances
- V2 API support for enhanced features (completed tasks, inbox, tags, search)
"""

import asyncio
import json
import secrets
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import httpx
from ticktick.oauth2 import OAuth2

from ticktick_mcp_py.config import get_credentials, get_token_cache_path, get_v2_credentials

# Retry configuration
MAX_RETRIES = 3
RETRY_DELAY = 1.0  # seconds
RETRY_BACKOFF = 2.0  # exponential backoff multiplier

# Singleton client instance
_client_instance: Optional["AsyncTickTickClient"] = None
_client_lock = asyncio.Lock()


def _reset_client() -> None:
    """Reset the singleton client (for testing)."""
    global _client_instance
    _client_instance = None


class AsyncTickTickClient:
    """Async client for TickTick Open API using httpx (AC-001, AC-003).

    Uses httpx.AsyncClient for non-blocking HTTP requests.
    Implements retry logic for transient failures.
    Supports V2 API for enhanced features (completed tasks, inbox, tags, search).
    """

    BASE_URL = "https://api.ticktick.com/open/v1"
    V2_BASE_URL = "https://api.ticktick.com/api/v2"
    V2_USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:123.0) Gecko/20100101 Firefox/123.0"

    def __init__(self, access_token: str):
        """Initialize client with OAuth access token.

        Args:
            access_token: Valid OAuth2 access token for TickTick API
        """
        self.access_token = access_token
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
        }
        self._http_client: Optional[httpx.AsyncClient] = None
        self._client: Optional[httpx.AsyncClient] = None  # Alias for test compatibility

        # V2 API session state (AC-002)
        self._v2_token: Optional[str] = None
        self._v2_client: Optional[httpx.AsyncClient] = None

        # Inbox ID cache (AC-007)
        self._inbox_id: Optional[str] = None

        # HTTP status of the last failed V2 login, None if none failed
        self._v2_login_status: Optional[int] = None

    async def _get_http_client(self) -> httpx.AsyncClient:
        """Get or create the httpx AsyncClient."""
        if self._http_client is None:
            self._http_client = httpx.AsyncClient(
                base_url=self.BASE_URL,
                headers=self.headers,
                timeout=30.0,
            )
            self._client = self._http_client
        return self._http_client

    async def _request(
        self,
        method: str,
        path: str,
        json: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Make an HTTP request with retry logic.

        Args:
            method: HTTP method (GET, POST, DELETE)
            path: API path (e.g., /project, /task)
            json: Optional JSON body for POST requests
            params: Optional query parameters

        Returns:
            Parsed JSON response

        Raises:
            httpx.HTTPStatusError: For HTTP errors (4xx, 5xx)
            httpx.ConnectError: After all retries exhausted
        """
        client = await self._get_http_client()
        last_exception = None
        delay = RETRY_DELAY

        for attempt in range(MAX_RETRIES):
            try:
                response = await client.request(
                    method, path, json=json, params=params
                )
                response.raise_for_status()
                if response.text:
                    return response.json()
                return {}
            except (httpx.ConnectError, httpx.TimeoutException) as e:
                last_exception = e
                if attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(delay)
                    delay *= RETRY_BACKOFF
            except httpx.HTTPStatusError:
                # Don't retry HTTP errors (4xx, 5xx)
                raise

        # All retries exhausted
        raise last_exception

    async def list_projects(self) -> List[Dict[str, Any]]:
        """Get all projects.

        Returns:
            List of project dictionaries
        """
        return await self._request("GET", "/project")

    async def list_tasks(
        self, project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get all tasks, optionally filtered by project.

        Args:
            project_id: Optional project ID to filter by

        Returns:
            List of task dictionaries
        """
        if project_id:
            data = await self._request("GET", f"/project/{project_id}/data")
            return data.get("tasks", [])
        else:
            # Get tasks from all projects
            projects = await self.list_projects()
            all_tasks = []
            for project in projects:
                data = await self._request("GET", f"/project/{project['id']}/data")
                tasks = data.get("tasks", [])
                # Add project name to each task for context
                for task in tasks:
                    task["_project_name"] = project["name"]
                all_tasks.extend(tasks)
            return all_tasks

    async def get_task(self, project_id: str, task_id: str) -> Dict[str, Any]:
        """Get a single task by project ID and task ID.

        Args:
            project_id: The project ID
            task_id: The task ID

        Returns:
            Task dictionary
        """
        return await self._request("GET", f"/project/{project_id}/task/{task_id}")

    async def create_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new task.

        Args:
            task_data: Task data dictionary

        Returns:
            Created task dictionary
        """
        return await self._request("POST", "/task", json=task_data)

    async def update_task(
        self, task_id: str, task_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update an existing task.

        Args:
            task_id: The task ID
            task_data: Updated task data

        Returns:
            Updated task dictionary
        """
        return await self._request("POST", f"/task/{task_id}", json=task_data)

    async def complete_task(self, project_id: str, task_id: str) -> Dict[str, Any]:
        """Mark a task as complete.

        Args:
            project_id: The project ID
            task_id: The task ID

        Returns:
            Response dictionary (may be empty)
        """
        return await self._request(
            "POST", f"/project/{project_id}/task/{task_id}/complete"
        )

    async def delete_task(self, project_id: str, task_id: str) -> Dict[str, Any]:
        """Delete a task.

        Args:
            project_id: The project ID
            task_id: The task ID

        Returns:
            Response dictionary (may be empty)
        """
        return await self._request("DELETE", f"/project/{project_id}/task/{task_id}")

    # ========== Habits (Open API V1) ==========

    async def list_habits(self) -> List[Dict[str, Any]]:
        """Get all habits, including archived ones (status 1)."""
        return await self._request("GET", "/habit")

    async def get_habit(self, habit_id: str) -> Dict[str, Any]:
        """Get a single habit by ID."""
        return await self._request("GET", f"/habit/{habit_id}")

    async def create_habit(self, habit_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a habit. habit_data must contain at least "name"."""
        return await self._request("POST", "/habit", json=habit_data)

    async def update_habit(
        self, habit_id: str, habit_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update a habit with the given fields."""
        return await self._request("POST", f"/habit/{habit_id}", json=habit_data)

    async def checkin_habit(
        self,
        habit_id: str,
        stamp: int,
        value: float = 1.0,
        goal: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Create or update the check-in of a habit for one day.

        Args:
            habit_id: The habit ID
            stamp: Day as int in YYYYMMDD format (e.g., 20260407)
            value: Check-in value (1.0 for yes/no habits, amount otherwise)
            goal: Optional goal for that day (API default 1.0)
        """
        payload: Dict[str, Any] = {"stamp": stamp, "value": value}
        if goal is not None:
            payload["goal"] = goal
        return await self._request(
            "POST", f"/habit/{habit_id}/checkin", json=payload
        )

    async def get_habit_checkins(
        self, habit_ids: List[str], from_stamp: int, to_stamp: int
    ) -> List[Dict[str, Any]]:
        """Get check-ins of one or more habits in a date range.

        Args:
            habit_ids: Habit IDs
            from_stamp: First day, YYYYMMDD int (inclusive)
            to_stamp: Last day, YYYYMMDD int (inclusive)

        The API treats "to" as exclusive (verified live 2026-12-20: from=to
        returns nothing), so one day is added here.
        """
        last_day = datetime.strptime(str(to_stamp), "%Y%m%d")
        api_to = int((last_day + timedelta(days=1)).strftime("%Y%m%d"))
        return await self._request(
            "GET",
            "/habit/checkins",
            params={
                "habitIds": ",".join(habit_ids),
                "from": from_stamp,
                "to": api_to,
            },
        )

    async def close(self) -> None:
        """Close the HTTP client."""
        if self._http_client:
            await self._http_client.aclose()
            self._http_client = None
            self._client = None
        if self._v2_client:
            await self._v2_client.aclose()
            self._v2_client = None

    # ========== V2 API Methods (AC-002) ==========

    def _generate_device_header(self) -> str:
        """Generate x-device header for V2 API requests.

        Returns:
            JSON string with device information for V2 API authentication.
        """
        device_id = "66e7" + secrets.token_hex(10)
        return (
            f'{{"platform":"web","os":"macOS 10.15.7","device":"Safari 605.1.15",'
            f'"name":"","version":6060,"id":"{device_id}",'
            f'"channel":"website","campaign":"","websocket":""}}'
        )

    def has_v2_session(self) -> bool:
        """Check if V2 API session is active (AC-002).

        Returns:
            True if V2 session token exists.
        """
        return self._v2_token is not None

    async def ensure_v2_session(self) -> bool:
        """Try to establish V2 session if credentials are available.

        This method should be called before using V2 features to ensure
        the session is established (or re-established after restart).

        Returns:
            True if V2 session is active or was successfully established.
        """
        return await self._ensure_v2_session()

    def v2_not_configured_message(self, feature: str) -> str:
        """Generate a helpful message when V2 API is not configured (AC-003).

        Args:
            feature: The V2 feature that was requested (e.g., "completed tasks")

        Returns:
            A user-friendly message explaining how to enable the feature.
        """
        if get_v2_credentials() and self._v2_login_status is not None:
            return (
                f"V2 login failed (HTTP {self._v2_login_status}) - {feature} requires V2 "
                f"authentication. TICKTICK_USERNAME and TICKTICK_PASSWORD are set, "
                f"but TickTick rejected the sign-in."
            )
        return (
            f"V2 API not configured - {feature} requires V2 authentication. "
            f"Set TICKTICK_USERNAME and TICKTICK_PASSWORD in your .env file to enable this feature."
        )

    async def _v2_login(self, username: str, password: str) -> Optional[str]:
        """Login to V2 API and get session token (AC-002).

        Args:
            username: TickTick username (email)
            password: TickTick password

        Returns:
            Session token if successful, None otherwise.
        """
        if self._v2_token:
            return self._v2_token

        headers = {
            "User-Agent": self.V2_USER_AGENT,
            "x-device": self._generate_device_header(),
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.V2_BASE_URL}/user/signon?wc=true&remember=true",
                json={"username": username, "password": password},
                headers=headers,
            )

            if response.status_code != 200:
                self._v2_login_status = response.status_code
                return None

            data = response.json()
            token = data.get("token")

            if token:
                self._v2_token = token
                # Create persistent V2 client with session cookie
                self._v2_client = httpx.AsyncClient(
                    base_url=self.V2_BASE_URL,
                    headers={
                        "User-Agent": self.V2_USER_AGENT,
                        "x-device": self._generate_device_header(),
                        "Content-Type": "application/json",
                    },
                    cookies={"t": token},
                    timeout=30.0,
                )

            return token

    async def _ensure_v2_session(self) -> bool:
        """Ensure V2 API session is active, logging in if needed (AC-002).

        Returns:
            True if V2 session is available, False otherwise.
        """
        if self._v2_token:
            return True

        credentials = get_v2_credentials()
        if not credentials:
            return False

        username, password = credentials
        token = await self._v2_login(username, password)
        return token is not None

    async def _v2_request(
        self,
        method: str,
        path: str,
        json: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Make a V2 API request (AC-002).

        Args:
            method: HTTP method (GET, POST, DELETE)
            path: API path (without /api/v2 prefix)
            json: Optional JSON body
            params: Optional query parameters

        Returns:
            Parsed JSON response or None if V2 not available.
        """
        if not await self._ensure_v2_session():
            return None

        if self._v2_client is None:
            return None

        response = await self._v2_client.request(
            method, path, json=json, params=params
        )

        if response.status_code != 200:
            return None

        if response.text:
            return response.json()
        return {}

    async def list_completed_tasks(
        self, project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get all completed tasks via V2 API (AC-004).

        Args:
            project_id: Optional project ID to filter by

        Returns:
            List of completed task dictionaries, empty list if V2 not available.
        """
        result = await self._v2_request(
            "GET",
            "/project/all/completedInAll/",
            params={"from": "", "to": "", "limit": 500},
        )

        if result is None:
            return []

        tasks = result if isinstance(result, list) else []

        # Filter by project if specified
        if project_id:
            tasks = [t for t in tasks if t.get("projectId") == project_id]

        return tasks

    async def update_completed_task(
        self,
        task_id: str,
        project_id: str,
        title: Optional[str] = None,
        completed_time: Optional[str] = None,
        content: Optional[str] = None,
        priority: Optional[int] = None,
    ) -> Optional[Dict[str, Any]]:
        """Update a completed task via V2 API (AC-005).

        Args:
            task_id: The task ID
            project_id: The project ID
            title: New title (optional)
            completed_time: New completion timestamp (optional)
            content: New content/description (optional)
            priority: New priority (optional)

        Returns:
            Updated task dictionary, or None if V2 not available.
        """
        if not await self._ensure_v2_session():
            return None

        # Build payload with required fields
        payload: Dict[str, Any] = {
            "id": task_id,
            "projectId": project_id,
            "status": 2,  # Keep task completed
        }

        # Add optional fields if provided
        if title is not None:
            payload["title"] = title
        if completed_time is not None:
            payload["completedTime"] = completed_time
        if content is not None:
            payload["content"] = content
        if priority is not None:
            payload["priority"] = priority

        return await self._v2_request("POST", f"/task/{task_id}", json=payload)

    @staticmethod
    def _sort_key_german(title: str) -> str:
        """Sort key that handles German umlauts correctly (AC-006).

        Converts: ä->ae, ö->oe, ü->ue, ß->ss for sorting purposes.
        """
        title = title.lower()
        replacements = {
            "ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss",
            "Ä": "ae", "Ö": "oe", "Ü": "ue"
        }
        for old, new in replacements.items():
            title = title.replace(old, new)
        return title

    @staticmethod
    def _parse_completed_time(time_str: Optional[str]) -> Optional[datetime]:
        """Parse completedTime string to datetime."""
        if not time_str:
            return None

        formats = [
            "%Y-%m-%dT%H:%M:%S.%f%z",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%dT%H:%M:%SZ",
            "%Y-%m-%dT%H:%M:%S.%fZ",
            "%Y-%m-%dT%H:%M:%S+0000",
        ]

        for fmt in formats:
            try:
                return datetime.strptime(time_str, fmt)
            except ValueError:
                continue

        try:
            return datetime.fromisoformat(time_str.replace("Z", "+00:00"))
        except Exception:
            return None

    def _is_already_sorted(self, tasks: List[Dict[str, Any]]) -> bool:
        """Check if tasks are already in correct alphabetical order (AC-006).

        TickTick displays completed tasks in DESCENDING order by completedTime
        (newest first). So alphabetically first items should have NEWEST timestamps.
        """
        if len(tasks) <= 1:
            return True

        # Sort alphabetically by title
        sorted_tasks = sorted(tasks, key=lambda t: self._sort_key_german(t.get("title", "")))

        # Check if completion times are in descending order (newest first = alphabetically first)
        prev_time = None
        for task in sorted_tasks:
            current_time = self._parse_completed_time(task.get("completedTime"))
            if current_time is None:
                return False  # Missing timestamp needs update

            if prev_time is not None:
                if current_time >= prev_time:
                    return False  # Should be strictly descending

            prev_time = current_time

        return True

    def _calculate_timestamps(
        self, tasks: List[Dict[str, Any]]
    ) -> List[tuple[Dict[str, Any], str]]:
        """Calculate new timestamps for alphabetically sorted tasks (AC-006).

        TickTick displays completed tasks in DESCENDING order by completedTime
        (newest first). So alphabetically first items need the NEWEST timestamps.
        """
        # Sort alphabetically
        sorted_tasks = sorted(tasks, key=lambda t: self._sort_key_german(t.get("title", "")))

        # Base time far in the past
        base_time = datetime(2020, 1, 1, 0, 0, 0)

        # Alphabetically first (i=0) gets highest offset (newest time)
        # Alphabetically last gets lowest offset (oldest time)
        assignments = []
        total = len(sorted_tasks)
        for i, task in enumerate(sorted_tasks):
            offset_minutes = total - i  # First task gets highest offset
            new_time = base_time + timedelta(minutes=offset_minutes)
            time_str = new_time.strftime("%Y-%m-%dT%H:%M:%S") + "+0000"
            assignments.append((task, time_str))

        return assignments

    async def sort_completed_tasks(
        self, project_id: str
    ) -> Optional[Dict[str, Any]]:
        """Sort completed tasks alphabetically by title (AC-006).

        Updates completedTime timestamps to achieve alphabetical ordering
        in TickTick's completed tasks view.

        Args:
            project_id: The project ID to sort completed tasks in

        Returns:
            Dict with 'total' and 'updated' counts, or None if V2 not available.
        """
        if not await self._ensure_v2_session():
            return None

        # Get completed tasks for this project
        tasks = await self.list_completed_tasks(project_id)

        if not tasks:
            return {"total": 0, "updated": 0, "message": "No completed tasks found"}

        # Check if already sorted
        if self._is_already_sorted(tasks):
            return {"total": len(tasks), "updated": 0, "message": "Already sorted"}

        # Calculate new timestamps
        assignments = self._calculate_timestamps(tasks)

        # Update tasks that need new timestamps
        updated = 0
        for task, new_time_str in assignments:
            current_time = task.get("completedTime", "")
            if current_time != new_time_str:
                result = await self.update_completed_task(
                    task_id=task["id"],
                    project_id=project_id,
                    completed_time=new_time_str,
                )
                if result:
                    updated += 1

        return {
            "total": len(tasks),
            "updated": updated,
            "message": f"Sorted {updated} of {len(tasks)} tasks"
        }

    # ========== V2 Inbox Support (AC-007) ==========

    async def get_inbox_id(self) -> Optional[str]:
        """Get the Inbox project ID via V2 batch endpoint (AC-007).

        The Inbox is a special project that doesn't appear in V1 project list.
        Its ID is obtained from the V2 batch/check endpoint.

        Returns:
            Inbox project ID, or None if V2 not available.
        """
        if self._inbox_id:
            return self._inbox_id

        # Use /batch/check/0 (checkpoint in path, not query param)
        result = await self._v2_request("GET", "/batch/check/0")

        if result is None:
            return None

        inbox_id = result.get("inboxId")
        if inbox_id:
            self._inbox_id = inbox_id

        return inbox_id

    async def list_inbox_tasks(self) -> List[Dict[str, Any]]:
        """Get all tasks from the Inbox project (AC-007).

        Returns:
            List of inbox tasks, empty list if V2 not available.
        """
        inbox_id = await self.get_inbox_id()

        if inbox_id is None:
            return []

        # Use V1 API with resolved Inbox ID
        data = await self._request("GET", f"/project/{inbox_id}/data")
        return data.get("tasks", [])

    # ========== V2 Tags Support (AC-008) ==========

    async def list_tags(self) -> List[Dict[str, Any]]:
        """Get all tags via V2 API (AC-008).

        Returns:
            List of tags, empty list if V2 not available or on error.
        """
        if not await self._ensure_v2_session():
            return []

        result = await self._v2_request("GET", "/tags")

        if result is None:
            return []

        return result if isinstance(result, list) else []

    async def add_tag_to_task(self, task: Dict[str, Any], tag_name: str) -> bool:
        """Add a tag to a task via V2 API (AC-009).

        Args:
            task: The task dict (must include id, projectId, and optionally tags)
            tag_name: The name of the tag to add

        Returns:
            True if successful, False otherwise.
        """
        if not await self._ensure_v2_session():
            return False

        task_id = task.get("id")
        project_id = task.get("projectId")

        if not task_id or not project_id:
            return False

        # Get existing tags and add new one
        existing_tags = task.get("tags", []) or []
        if tag_name in existing_tags:
            return True  # Tag already exists

        new_tags = existing_tags + [tag_name]

        # Update task with new tags via V2 API
        payload = {
            "id": task_id,
            "projectId": project_id,
            "tags": new_tags,
        }

        result = await self._v2_request("POST", f"/task/{task_id}", json=payload)

        return result is not None

    async def remove_tag_from_task(self, task: Dict[str, Any], tag_name: str) -> bool:
        """Remove a tag from a task via V2 API (AC-010).

        Args:
            task: The task dict (must include id, projectId, and tags)
            tag_name: The name of the tag to remove

        Returns:
            True if successful, False otherwise.
        """
        if not await self._ensure_v2_session():
            return False

        task_id = task.get("id")
        project_id = task.get("projectId")

        if not task_id or not project_id:
            return False

        # Get existing tags and remove the specified one
        existing_tags = task.get("tags", []) or []
        if tag_name not in existing_tags:
            return True  # Tag already not present (idempotent)

        new_tags = [t for t in existing_tags if t != tag_name]

        # Update task with new tags via V2 API
        payload = {
            "id": task_id,
            "projectId": project_id,
            "tags": new_tags,
        }

        result = await self._v2_request("POST", f"/task/{task_id}", json=payload)

        return result is not None

    # ========== V2 Create Project (AC-001) ==========

    async def create_project(
        self,
        name: str,
        color: Optional[str] = None,
        view_mode: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Create a new project via V2 API (AC-001).

        Args:
            name: Project name (required)
            color: Optional hex color string (e.g., '#FF6347')
            view_mode: Optional view mode ('list', 'kanban', 'timeline')

        Returns:
            Created project dictionary, or None if V2 not available.
        """
        if not await self._ensure_v2_session():
            return None

        payload: Dict[str, Any] = {"name": name}
        if color is not None:
            payload["color"] = color
        if view_mode is not None:
            payload["viewMode"] = view_mode

        return await self._v2_request("POST", "/project", json=payload)

    async def delete_project(
        self,
        project_id: str,
    ) -> Optional[Dict[str, Any]]:
        """Delete a project via V2 API (AC-007).

        Args:
            project_id: The project ID to delete

        Returns:
            Response dictionary, or None if V2 not available.
        """
        if not await self._ensure_v2_session():
            return None

        return await self._v2_request("DELETE", f"/project/{project_id}")

    # ========== Search (AC-011) ==========

    async def _get_all_open_tasks(self) -> List[Dict[str, Any]]:
        """Get all open tasks from every project plus the Inbox via V1.

        The Inbox does not appear in the V1 project list, but V1 accepts the
        alias "inbox" as project ID, so no V2 session is needed.

        Returns:
            List of open tasks, each with "_project_name" set.
        """
        all_tasks = await self.list_tasks()
        inbox = await self._request("GET", "/project/inbox/data")
        for task in inbox.get("tasks", []):
            task["_project_name"] = "Inbox"
            all_tasks.append(task)
        return all_tasks

    async def search_tasks(self, query: str) -> List[Dict[str, Any]]:
        """Search open tasks by title, content or checklist items (AC-011).

        Uses the V1 API only, covering all projects and the Inbox. Completed
        tasks are not included (V1 does not return them).

        Args:
            query: Search query string (case-insensitive)

        Returns:
            List of matching tasks, empty list if no matches.
        """
        query_lower = query.lower()
        matches = []

        for task in await self._get_all_open_tasks():
            fields = [task.get("title") or "", task.get("content") or "", task.get("desc") or ""]
            fields.extend(item.get("title") or "" for item in task.get("items") or [])

            if any(query_lower in field.lower() for field in fields):
                matches.append(task)

        return matches


def _load_valid_cached_token(token_cache_path: str) -> Optional[Dict[str, Any]]:
    """Read the token cache directly and return it only if still valid.

    ticktick-py's OAuth2 constructor unconditionally falls back to an
    interactive webbrowser-open + blocking input() re-auth flow when the
    cached token is missing or expired (TickTick issues no refresh_token,
    per ticktick.oauth2.OAuth2.validate_token). That flow cannot complete
    inside this MCP server's non-interactive stdio subprocess -- stdin is
    the JSON-RPC channel, not a TTY -- so an expired token must be caught
    here and turned into a clean error before OAuth2() is ever constructed.
    """
    try:
        with open(token_cache_path) as f:
            token_info = json.load(f)
    except (IOError, json.JSONDecodeError):
        return None

    if not token_info or "expire_time" not in token_info:
        return None

    if token_info["expire_time"] - int(time.time()) < 60:
        return None

    return token_info


async def get_client() -> AsyncTickTickClient:
    """Get or create the singleton AsyncTickTickClient instance (AC-002).

    Returns:
        The singleton client instance

    Raises:
        ValueError: If no valid OAuth token is found
    """
    global _client_instance

    async with _client_lock:
        if _client_instance is None:
            client_id, client_secret = get_credentials()
            token_cache_path = get_token_cache_path()

            if _load_valid_cached_token(token_cache_path) is None:
                raise ValueError(
                    f"No valid OAuth token at {token_cache_path}. "
                    "The cached token is missing or expired and TickTick "
                    "issues no refresh_token, so it must be renewed "
                    "interactively from a real terminal (not via an MCP "
                    "tool call). Run: uv run ticktick-mcp-reauth"
                )

            # Cache already validated above -- safe to let OAuth2 load it.
            auth_client = OAuth2(
                client_id=client_id,
                client_secret=client_secret,
                redirect_uri="http://localhost:8080",
                cache_path=token_cache_path,
            )

            if not auth_client.access_token_info:
                raise ValueError(
                    f"No OAuth token found at {token_cache_path}. "
                    "Please authenticate first."
                )

            access_token = auth_client.access_token_info["access_token"]
            _client_instance = AsyncTickTickClient(access_token)

        return _client_instance

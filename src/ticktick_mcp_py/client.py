"""Async HTTP client for TickTick API (AC-001, AC-002, AC-003).

This module provides:
- AsyncTickTickClient: Async HTTP client using httpx
- get_client(): Singleton factory for client instances
"""

import asyncio
from typing import Optional, Dict, Any, List
import httpx
from ticktick.oauth2 import OAuth2

from ticktick_mcp_py.config import get_credentials, get_token_cache_path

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
    """

    BASE_URL = "https://api.ticktick.com/open/v1"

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
    ) -> Any:
        """Make an HTTP request with retry logic.

        Args:
            method: HTTP method (GET, POST, DELETE)
            path: API path (e.g., /project, /task)
            json: Optional JSON body for POST requests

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
                response = await client.request(method, path, json=json)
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

    async def close(self) -> None:
        """Close the HTTP client."""
        if self._http_client:
            await self._http_client.aclose()
            self._http_client = None
            self._client = None


async def get_client() -> AsyncTickTickClient:
    """Get or create the singleton AsyncTickTickClient instance (AC-002).

    Returns:
        The singleton client instance

    Raises:
        ValueError: If no OAuth token is found
    """
    global _client_instance

    async with _client_lock:
        if _client_instance is None:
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
                    f"No OAuth token found at {token_cache_path}. "
                    "Please authenticate first."
                )

            access_token = auth_client.access_token_info["access_token"]
            _client_instance = AsyncTickTickClient(access_token)

        return _client_instance

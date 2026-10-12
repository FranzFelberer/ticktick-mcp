"""Tests for the async client module (AC-001, AC-002, AC-003)."""

import os
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import httpx


class TestAsyncTickTickClient:
    """Tests for AsyncTickTickClient class."""

    @pytest.fixture
    def mock_response(self):
        """Create a mock httpx response."""
        response = MagicMock()
        response.status_code = 200
        response.raise_for_status = MagicMock()
        return response

    @pytest.mark.asyncio
    async def test_client_uses_httpx_async_client(self):
        """Client uses httpx.AsyncClient for HTTP requests (AC-001)."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        assert hasattr(client, "_client")
        # Client should be created lazily or be an httpx.AsyncClient

    @pytest.mark.asyncio
    async def test_client_sets_authorization_header(self):
        """Client sets Bearer token in Authorization header."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="my_secret_token")
        assert "Authorization" in client.headers
        assert client.headers["Authorization"] == "Bearer my_secret_token"

    @pytest.mark.asyncio
    async def test_client_sets_content_type_header(self):
        """Client sets Content-Type to application/json."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        assert client.headers["Content-Type"] == "application/json"

    @pytest.mark.asyncio
    async def test_list_projects_returns_projects(self):
        """list_projects returns list of projects from API."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_projects = [
            {"id": "proj1", "name": "Work"},
            {"id": "proj2", "name": "Personal"},
        ]

        with patch.object(
            AsyncTickTickClient, "_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = mock_projects
            client = AsyncTickTickClient(access_token="test_token")
            projects = await client.list_projects()

            assert len(projects) == 2
            assert projects[0]["name"] == "Work"
            mock_request.assert_called_once_with("GET", "/project")

    @pytest.mark.asyncio
    async def test_list_tasks_without_project(self):
        """list_tasks without project_id fetches from all projects."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_projects = [{"id": "proj1", "name": "Work"}]
        mock_project_data = {"tasks": [{"id": "task1", "title": "Test Task"}]}

        with patch.object(
            AsyncTickTickClient, "_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.side_effect = [mock_projects, mock_project_data]
            client = AsyncTickTickClient(access_token="test_token")
            tasks = await client.list_tasks()

            assert len(tasks) == 1
            assert tasks[0]["title"] == "Test Task"
            assert tasks[0]["_project_name"] == "Work"

    @pytest.mark.asyncio
    async def test_list_tasks_with_project_id(self):
        """list_tasks with project_id fetches from specific project."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_project_data = {"tasks": [{"id": "task1", "title": "Project Task"}]}

        with patch.object(
            AsyncTickTickClient, "_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = mock_project_data
            client = AsyncTickTickClient(access_token="test_token")
            tasks = await client.list_tasks(project_id="proj1")

            assert len(tasks) == 1
            mock_request.assert_called_once_with("GET", "/project/proj1/data")

    @pytest.mark.asyncio
    async def test_get_task(self):
        """get_task fetches a single task by project and task ID."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_task = {"id": "task123", "title": "My Task"}

        with patch.object(
            AsyncTickTickClient, "_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = mock_task
            client = AsyncTickTickClient(access_token="test_token")
            task = await client.get_task(project_id="proj1", task_id="task123")

            assert task["title"] == "My Task"
            mock_request.assert_called_once_with("GET", "/project/proj1/task/task123")

    @pytest.mark.asyncio
    async def test_create_task(self):
        """create_task posts task data and returns created task."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        task_data = {"title": "New Task", "projectId": "proj1"}
        created_task = {"id": "new123", "title": "New Task", "projectId": "proj1"}

        with patch.object(
            AsyncTickTickClient, "_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = created_task
            client = AsyncTickTickClient(access_token="test_token")
            result = await client.create_task(task_data)

            assert result["id"] == "new123"
            mock_request.assert_called_once_with("POST", "/task", json=task_data)

    @pytest.mark.asyncio
    async def test_update_task(self):
        """update_task posts updated data and returns updated task."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        task_data = {"id": "task123", "title": "Updated Task"}
        updated_task = {"id": "task123", "title": "Updated Task"}

        with patch.object(
            AsyncTickTickClient, "_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = updated_task
            client = AsyncTickTickClient(access_token="test_token")
            result = await client.update_task(task_id="task123", task_data=task_data)

            assert result["title"] == "Updated Task"
            mock_request.assert_called_once_with(
                "POST", "/task/task123", json=task_data
            )

    @pytest.mark.asyncio
    async def test_complete_task(self):
        """complete_task marks task as complete via API."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.object(
            AsyncTickTickClient, "_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = {}
            client = AsyncTickTickClient(access_token="test_token")
            result = await client.complete_task(project_id="proj1", task_id="task123")

            mock_request.assert_called_once_with(
                "POST", "/project/proj1/task/task123/complete"
            )

    @pytest.mark.asyncio
    async def test_delete_task(self):
        """delete_task removes task via API."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.object(
            AsyncTickTickClient, "_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = {}
            client = AsyncTickTickClient(access_token="test_token")
            await client.delete_task(project_id="proj1", task_id="task123")

            mock_request.assert_called_once_with(
                "DELETE", "/project/proj1/task/task123"
            )


class TestClientSingleton:
    """Tests for client singleton pattern (AC-002)."""

    @pytest.mark.asyncio
    async def test_get_client_returns_same_instance(self):
        """get_client returns the same client instance on repeated calls."""
        from ticktick_mcp_py.client import get_client, _reset_client

        # Reset any existing client
        _reset_client()

        with patch("ticktick_mcp_py.client.get_credentials") as mock_creds:
            with patch("ticktick_mcp_py.client.get_token_cache_path") as mock_path:
                with patch("ticktick_mcp_py.client._load_valid_cached_token") as mock_load:
                    with patch("ticktick_mcp_py.client.OAuth2") as mock_oauth:
                        mock_creds.return_value = ("client_id", "client_secret")
                        mock_path.return_value = ".token-oauth"
                        mock_load.return_value = {"access_token": "cached_token"}
                        mock_oauth.return_value.access_token_info = {
                            "access_token": "test_token"
                        }

                        client1 = await get_client()
                        client2 = await get_client()

                        assert client1 is client2
                        # OAuth should only be called once
                        assert mock_oauth.call_count == 1

        _reset_client()

    @pytest.mark.asyncio
    async def test_get_client_raises_without_token(self):
        """get_client raises ValueError if no valid cached OAuth token exists."""
        from ticktick_mcp_py.client import get_client, _reset_client

        _reset_client()

        with patch("ticktick_mcp_py.client.get_credentials") as mock_creds:
            with patch("ticktick_mcp_py.client.get_token_cache_path") as mock_path:
                with patch("ticktick_mcp_py.client._load_valid_cached_token") as mock_load:
                    mock_creds.return_value = ("client_id", "client_secret")
                    mock_path.return_value = ".token-oauth"
                    mock_load.return_value = None

                    with pytest.raises(ValueError, match="No valid OAuth token"):
                        await get_client()

        _reset_client()


class TestLoadValidCachedToken:
    """Tests for _load_valid_cached_token (guards against ticktick-py's
    OAuth2 falling back to an interactive webbrowser+input() re-auth flow
    when called from inside the non-interactive MCP server subprocess)."""

    def test_returns_none_when_file_missing(self, tmp_path):
        from ticktick_mcp_py.client import _load_valid_cached_token

        missing_path = str(tmp_path / "does-not-exist.json")

        assert _load_valid_cached_token(missing_path) is None

    def test_returns_none_when_expired(self, tmp_path):
        import json
        import time
        from ticktick_mcp_py.client import _load_valid_cached_token

        cache_path = tmp_path / ".token-oauth"
        cache_path.write_text(json.dumps({
            "access_token": "stale_token",
            "expire_time": int(time.time()) - 3600,
        }))

        assert _load_valid_cached_token(str(cache_path)) is None

    def test_returns_token_when_valid(self, tmp_path):
        import json
        import time
        from ticktick_mcp_py.client import _load_valid_cached_token

        cache_path = tmp_path / ".token-oauth"
        token_info = {
            "access_token": "fresh_token",
            "expire_time": int(time.time()) + 3600,
        }
        cache_path.write_text(json.dumps(token_info))

        assert _load_valid_cached_token(str(cache_path)) == token_info

    def test_returns_none_on_malformed_json(self, tmp_path):
        from ticktick_mcp_py.client import _load_valid_cached_token

        cache_path = tmp_path / ".token-oauth"
        cache_path.write_text("not valid json")

        assert _load_valid_cached_token(str(cache_path)) is None


class TestClientRetry:
    """Tests for retry logic in async client."""

    @pytest.mark.asyncio
    async def test_request_retries_on_connection_error(self):
        """Client retries on connection errors."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")

        call_count = 0

        async def mock_request(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise httpx.ConnectError("Connection failed")
            response = MagicMock()
            response.status_code = 200
            response.json.return_value = {"success": True}
            response.raise_for_status = MagicMock()
            return response

        with patch.object(client, "_http_client") as mock_client:
            mock_client.request = mock_request
            result = await client._request("GET", "/test")

            assert call_count == 3
            assert result == {"success": True}

    @pytest.mark.asyncio
    async def test_request_does_not_retry_on_http_error(self):
        """Client does not retry on HTTP errors (4xx, 5xx)."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")

        async def mock_request(*args, **kwargs):
            response = MagicMock()
            response.status_code = 401
            response.raise_for_status.side_effect = httpx.HTTPStatusError(
                "Unauthorized", request=MagicMock(), response=response
            )
            return response

        with patch.object(client, "_http_client") as mock_client:
            mock_client.request = mock_request

            with pytest.raises(httpx.HTTPStatusError):
                await client._request("GET", "/test")


class TestV2ApiLogin:
    """Tests for V2 API session login (AC-002)."""

    @pytest.mark.asyncio
    async def test_v2_login_makes_post_request(self):
        """AC-002: V2 login POSTs to signon endpoint with credentials."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"token": "v2_session_token"}

        with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
            mock_post.return_value = mock_response

            client = AsyncTickTickClient(access_token="test_token")
            token = await client._v2_login("test@example.com", "password123")

            assert token == "v2_session_token"
            mock_post.assert_called_once()
            call_args = mock_post.call_args
            assert "user/signon" in call_args[0][0]
            assert call_args[1]["json"]["username"] == "test@example.com"
            assert call_args[1]["json"]["password"] == "password123"

    @pytest.mark.asyncio
    async def test_v2_login_caches_session(self):
        """AC-002: V2 session is cached after first login."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"token": "v2_session_token"}

        with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
            mock_post.return_value = mock_response

            client = AsyncTickTickClient(access_token="test_token")

            # First call - should make HTTP request
            await client._v2_login("test@example.com", "password123")
            assert mock_post.call_count == 1

            # Second call - should use cached session
            await client._ensure_v2_session()
            # Should not make another login request
            assert mock_post.call_count == 1

    @pytest.mark.asyncio
    async def test_v2_login_sets_x_device_header(self):
        """AC-002: V2 login sets x-device header."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"token": "v2_session_token"}

        with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
            mock_post.return_value = mock_response

            client = AsyncTickTickClient(access_token="test_token")
            await client._v2_login("test@example.com", "password123")

            call_args = mock_post.call_args
            headers = call_args[1].get("headers", {})
            assert "x-device" in headers
            assert "platform" in headers["x-device"]

    @pytest.mark.asyncio
    async def test_v2_login_returns_none_on_failure(self):
        """AC-002: V2 login returns None on authentication failure."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.text = "Unauthorized"

        with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
            mock_post.return_value = mock_response

            client = AsyncTickTickClient(access_token="test_token")
            token = await client._v2_login("wrong@example.com", "wrongpassword")

            assert token is None

    @pytest.mark.asyncio
    async def test_has_v2_session_false_initially(self):
        """AC-002: has_v2_session returns False before login."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        assert client.has_v2_session() is False

    @pytest.mark.asyncio
    async def test_has_v2_session_true_after_login(self):
        """AC-002: has_v2_session returns True after successful login."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"token": "v2_session_token"}

        with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
            mock_post.return_value = mock_response

            client = AsyncTickTickClient(access_token="test_token")
            await client._v2_login("test@example.com", "password123")

            assert client.has_v2_session() is True


class TestV2GracefulDegradation:
    """Tests for V2 API graceful degradation (AC-003)."""

    @pytest.mark.asyncio
    async def test_ensure_v2_session_returns_false_without_credentials(self):
        """AC-003: _ensure_v2_session returns False when V2 credentials not set."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")
            result = await client._ensure_v2_session()
            assert result is False

    @pytest.mark.asyncio
    async def test_v2_request_returns_none_without_credentials(self):
        """AC-003: _v2_request returns None when V2 credentials not set."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")
            result = await client._v2_request("GET", "/test/endpoint")
            assert result is None

    @pytest.mark.asyncio
    async def test_v2_not_configured_message(self):
        """AC-003: v2_not_configured_message returns helpful message."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        message = client.v2_not_configured_message("completed tasks")

        assert "V2 API not configured" in message
        assert "TICKTICK_USERNAME" in message
        assert "TICKTICK_PASSWORD" in message
        assert "completed tasks" in message

    @pytest.mark.asyncio
    async def test_v2_not_configured_message_reports_failed_login(self):
        """With credentials set, a rejected login is reported as such."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.dict(os.environ, {"TICKTICK_USERNAME": "u", "TICKTICK_PASSWORD": "p"}):
            client = AsyncTickTickClient(access_token="test_token")
            client._v2_login_status = 429
            message = client.v2_not_configured_message("tags")

            assert "V2 login failed (HTTP 429)" in message
            assert "not configured" not in message

    @pytest.mark.asyncio
    async def test_ensure_v2_session_returns_true_with_credentials(self):
        """AC-003: _ensure_v2_session returns True when credentials are set and login succeeds."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        test_env = {
            "TICKTICK_USERNAME": "test@example.com",
            "TICKTICK_PASSWORD": "password123",
        }

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"token": "v2_session_token"}

        with patch.dict(os.environ, test_env, clear=True):
            with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
                mock_post.return_value = mock_response

                client = AsyncTickTickClient(access_token="test_token")
                result = await client._ensure_v2_session()
                assert result is True


class TestV2CompletedTasks:
    """Tests for V2 API completed tasks (AC-004)."""

    @pytest.mark.asyncio
    async def test_list_completed_tasks_calls_v2_endpoint(self):
        """AC-004: list_completed_tasks calls V2 completedInAll endpoint."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_tasks = [
            {"id": "task1", "title": "Completed Task 1", "status": 2},
            {"id": "task2", "title": "Completed Task 2", "status": 2},
        ]

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"  # Simulate logged in

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_tasks

            tasks = await client.list_completed_tasks()

            assert len(tasks) == 2
            assert tasks[0]["title"] == "Completed Task 1"
            mock_request.assert_called_once()
            call_args = mock_request.call_args
            assert "completedInAll" in call_args[0][1]

    @pytest.mark.asyncio
    async def test_list_completed_tasks_filters_by_project(self):
        """AC-004: list_completed_tasks can filter by project_id."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_tasks = [
            {"id": "task1", "title": "Task 1", "projectId": "proj1"},
            {"id": "task2", "title": "Task 2", "projectId": "proj2"},
        ]

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_tasks

            tasks = await client.list_completed_tasks(project_id="proj1")

            assert len(tasks) == 1
            assert tasks[0]["projectId"] == "proj1"

    @pytest.mark.asyncio
    async def test_list_completed_tasks_returns_empty_without_v2(self):
        """AC-004: list_completed_tasks returns empty list without V2 credentials."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")
            tasks = await client.list_completed_tasks()

            assert tasks == []

    @pytest.mark.asyncio
    async def test_list_completed_tasks_returns_empty_on_api_error(self):
        """AC-004: list_completed_tasks returns empty list on API error."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = None  # Simulate API error

            tasks = await client.list_completed_tasks()

            assert tasks == []


class TestV2UpdateCompletedTask:
    """Tests for V2 API update completed task (AC-005)."""

    @pytest.mark.asyncio
    async def test_update_completed_task_calls_v2_endpoint(self):
        """AC-005: update_completed_task POSTs to V2 task endpoint."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = {"id": "task123", "title": "Updated Task"}

            result = await client.update_completed_task(
                task_id="task123",
                project_id="proj1",
                title="Updated Task",
            )

            assert result is not None
            assert result["title"] == "Updated Task"
            mock_request.assert_called_once()
            call_args = mock_request.call_args
            assert call_args[0][0] == "POST"
            assert "task/task123" in call_args[0][1]

    @pytest.mark.asyncio
    async def test_update_completed_task_sets_completed_time(self):
        """AC-005: update_completed_task can update completedTime."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = {"id": "task123"}

            await client.update_completed_task(
                task_id="task123",
                project_id="proj1",
                completed_time="2020-01-01T00:00:00+0000",
            )

            call_args = mock_request.call_args
            json_payload = call_args[1]["json"]
            assert json_payload["completedTime"] == "2020-01-01T00:00:00+0000"

    @pytest.mark.asyncio
    async def test_update_completed_task_returns_none_without_v2(self):
        """AC-005: update_completed_task returns None without V2 credentials."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")
            result = await client.update_completed_task(
                task_id="task123",
                project_id="proj1",
                title="Test",
            )

            assert result is None

    @pytest.mark.asyncio
    async def test_update_completed_task_preserves_status_completed(self):
        """AC-005: update_completed_task preserves status=2 (completed)."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = {"id": "task123"}

            await client.update_completed_task(
                task_id="task123",
                project_id="proj1",
                title="Test",
            )

            call_args = mock_request.call_args
            json_payload = call_args[1]["json"]
            assert json_payload["status"] == 2


class TestSortCompletedTasks:
    """Tests for sort completed tasks functionality (AC-006)."""

    @pytest.mark.asyncio
    async def test_sort_completed_tasks_updates_timestamps(self):
        """AC-006: sort_completed_tasks updates completedTime for alphabetical order."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        # Tasks in non-alphabetical order
        mock_tasks = [
            {"id": "2", "title": "Banana", "projectId": "proj1", "completedTime": "2020-01-01T00:00:00+0000"},
            {"id": "1", "title": "Apple", "projectId": "proj1", "completedTime": "2020-01-01T00:00:01+0000"},
            {"id": "3", "title": "Cherry", "projectId": "proj1", "completedTime": "2020-01-01T00:00:02+0000"},
        ]

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "list_completed_tasks", new_callable=AsyncMock) as mock_list:
            with patch.object(client, "update_completed_task", new_callable=AsyncMock) as mock_update:
                mock_list.return_value = mock_tasks
                mock_update.return_value = {"id": "test"}

                result = await client.sort_completed_tasks("proj1")

                # Should update tasks to achieve alphabetical order
                assert result["updated"] > 0
                assert mock_update.called

    @pytest.mark.asyncio
    async def test_sort_completed_tasks_skips_already_sorted(self):
        """AC-006: sort_completed_tasks skips if already sorted."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        # Tasks already in alphabetical order with correct timestamps
        mock_tasks = [
            {"id": "1", "title": "Apple", "projectId": "proj1", "completedTime": "2020-01-01T00:02:00+0000"},
            {"id": "2", "title": "Banana", "projectId": "proj1", "completedTime": "2020-01-01T00:01:00+0000"},
            {"id": "3", "title": "Cherry", "projectId": "proj1", "completedTime": "2020-01-01T00:00:00+0000"},
        ]

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "list_completed_tasks", new_callable=AsyncMock) as mock_list:
            with patch.object(client, "update_completed_task", new_callable=AsyncMock) as mock_update:
                mock_list.return_value = mock_tasks

                result = await client.sort_completed_tasks("proj1")

                # Should not update any tasks
                assert result["updated"] == 0
                assert not mock_update.called

    @pytest.mark.asyncio
    async def test_sort_completed_tasks_returns_none_without_v2(self):
        """AC-006: sort_completed_tasks returns None without V2 credentials."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")
            result = await client.sort_completed_tasks("proj1")

            assert result is None

    @pytest.mark.asyncio
    async def test_sort_completed_tasks_handles_german_umlauts(self):
        """AC-006: sort_completed_tasks sorts German umlauts correctly."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        # German words that should sort as: Apfel, Bär (Bear), Öl (Oil)
        mock_tasks = [
            {"id": "2", "title": "Öl", "projectId": "proj1", "completedTime": "2020-01-01T00:00:00+0000"},
            {"id": "1", "title": "Apfel", "projectId": "proj1", "completedTime": "2020-01-01T00:00:01+0000"},
            {"id": "3", "title": "Bär", "projectId": "proj1", "completedTime": "2020-01-01T00:00:02+0000"},
        ]

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "list_completed_tasks", new_callable=AsyncMock) as mock_list:
            with patch.object(client, "update_completed_task", new_callable=AsyncMock) as mock_update:
                mock_list.return_value = mock_tasks
                mock_update.return_value = {"id": "test"}

                result = await client.sort_completed_tasks("proj1")

                # Should process tasks
                assert result is not None


class TestV2InboxSupport:
    """Tests for V2 API Inbox support (AC-007)."""

    @pytest.mark.asyncio
    async def test_get_inbox_id_calls_v2_batch_endpoint(self):
        """AC-007: get_inbox_id calls V2 batch/check endpoint."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_batch_response = {
            "inboxId": "inbox123",
            "projectProfiles": [],
        }

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_batch_response

            inbox_id = await client.get_inbox_id()

            assert inbox_id == "inbox123"
            mock_request.assert_called_once()
            call_args = mock_request.call_args
            assert "batch/check" in call_args[0][1]

    @pytest.mark.asyncio
    async def test_get_inbox_id_caches_result(self):
        """AC-007: Inbox ID is cached after first resolution."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_batch_response = {
            "inboxId": "inbox123",
        }

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_batch_response

            # First call - should make request
            inbox_id1 = await client.get_inbox_id()
            assert mock_request.call_count == 1

            # Second call - should use cache
            inbox_id2 = await client.get_inbox_id()
            assert mock_request.call_count == 1  # No additional call

            assert inbox_id1 == inbox_id2 == "inbox123"

    @pytest.mark.asyncio
    async def test_get_inbox_id_returns_none_without_v2(self):
        """AC-007: get_inbox_id returns None without V2 credentials."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")
            inbox_id = await client.get_inbox_id()

            assert inbox_id is None

    @pytest.mark.asyncio
    async def test_list_inbox_tasks_uses_inbox_id(self):
        """AC-007: list_inbox_tasks uses resolved Inbox ID."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_tasks = [
            {"id": "task1", "title": "Inbox Task", "projectId": "inbox123"},
        ]

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"
        client._inbox_id = "inbox123"  # Pre-cached

        with patch.object(client, "_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = {"tasks": mock_tasks}

            tasks = await client.list_inbox_tasks()

            assert len(tasks) == 1
            assert tasks[0]["title"] == "Inbox Task"
            mock_request.assert_called_once()
            call_args = mock_request.call_args
            assert "inbox123" in call_args[0][1]

    @pytest.mark.asyncio
    async def test_list_inbox_tasks_resolves_inbox_id_if_not_cached(self):
        """AC-007: list_inbox_tasks resolves Inbox ID if not cached."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_batch_response = {"inboxId": "inbox456"}
        mock_tasks = [{"id": "task1", "title": "Inbox Task"}]

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_v2:
            with patch.object(client, "_request", new_callable=AsyncMock) as mock_v1:
                mock_v2.return_value = mock_batch_response
                mock_v1.return_value = {"tasks": mock_tasks}

                tasks = await client.list_inbox_tasks()

                # Should have called V2 to get inbox ID
                assert mock_v2.called
                assert "batch/check" in mock_v2.call_args[0][1]

    @pytest.mark.asyncio
    async def test_list_inbox_tasks_returns_empty_without_v2(self):
        """AC-007: list_inbox_tasks returns empty list without V2 credentials."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")
            tasks = await client.list_inbox_tasks()

            assert tasks == []


class TestListTags:
    """Tests for list_tags functionality (AC-008)."""

    @pytest.mark.asyncio
    async def test_list_tags_returns_tags_from_v2_api(self):
        """AC-008: list_tags returns tags from V2 API."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_tags = [
            {"name": "work", "label": "work", "color": "#ff0000"},
            {"name": "personal", "label": "personal", "color": "#00ff00"},
        ]

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_v2:
            mock_v2.return_value = mock_tags

            tags = await client.list_tags()

            mock_v2.assert_called_once_with("GET", "/tags")
            assert tags == mock_tags

    @pytest.mark.asyncio
    async def test_list_tags_returns_empty_list_without_v2(self):
        """AC-008: list_tags returns empty list when V2 not configured."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")
            tags = await client.list_tags()

            assert tags == []

    @pytest.mark.asyncio
    async def test_list_tags_returns_empty_list_on_v2_error(self):
        """AC-008: list_tags returns empty list on V2 API error."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_v2:
            mock_v2.return_value = None  # Simulates API error

            tags = await client.list_tags()

            assert tags == []


class TestAddTagToTask:
    """Tests for add_tag_to_task functionality (AC-009)."""

    @pytest.mark.asyncio
    async def test_add_tag_to_task_via_v2_api(self):
        """AC-009: add_tag_to_task updates task with new tag via V2 API."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_task = {
            "id": "task123",
            "projectId": "project456",
            "title": "Test Task",
            "tags": [],
        }
        mock_updated_task = {**mock_task, "tags": ["work"]}

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_v2:
            mock_v2.return_value = mock_updated_task

            result = await client.add_tag_to_task(mock_task, "work")

            assert result is True
            mock_v2.assert_called_once()
            # Verify the tag was added to the request
            call_args = mock_v2.call_args
            assert "work" in call_args[1]["json"]["tags"]

    @pytest.mark.asyncio
    async def test_add_tag_to_task_returns_false_without_v2(self):
        """AC-009: add_tag_to_task returns False when V2 not configured."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_task = {"id": "task123", "projectId": "project456", "title": "Test", "tags": []}

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")
            result = await client.add_tag_to_task(mock_task, "work")

            assert result is False

    @pytest.mark.asyncio
    async def test_add_tag_to_task_preserves_existing_tags(self):
        """AC-009: add_tag_to_task preserves existing tags when adding new one."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_task = {
            "id": "task123",
            "projectId": "project456",
            "title": "Test Task",
            "tags": ["existing"],
        }

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_v2:
            mock_v2.return_value = {**mock_task, "tags": ["existing", "work"]}

            result = await client.add_tag_to_task(mock_task, "work")

            assert result is True
            call_args = mock_v2.call_args
            tags_sent = call_args[1]["json"]["tags"]
            assert "existing" in tags_sent
            assert "work" in tags_sent

    @pytest.mark.asyncio
    async def test_add_tag_to_task_returns_false_on_error(self):
        """AC-009: add_tag_to_task returns False on V2 API error."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_task = {"id": "task123", "projectId": "project456", "title": "Test", "tags": []}

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_v2:
            mock_v2.return_value = None  # API error

            result = await client.add_tag_to_task(mock_task, "work")

            assert result is False


class TestRemoveTagFromTask:
    """Tests for remove_tag_from_task functionality (AC-010)."""

    @pytest.mark.asyncio
    async def test_remove_tag_from_task_via_v2_api(self):
        """AC-010: remove_tag_from_task removes tag via V2 API."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_task = {
            "id": "task123",
            "projectId": "project456",
            "title": "Test Task",
            "tags": ["work", "urgent"],
        }
        mock_updated_task = {**mock_task, "tags": ["urgent"]}

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_v2:
            mock_v2.return_value = mock_updated_task

            result = await client.remove_tag_from_task(mock_task, "work")

            assert result is True
            mock_v2.assert_called_once()
            # Verify the tag was removed in the request
            call_args = mock_v2.call_args
            assert "work" not in call_args[1]["json"]["tags"]
            assert "urgent" in call_args[1]["json"]["tags"]

    @pytest.mark.asyncio
    async def test_remove_tag_from_task_returns_false_without_v2(self):
        """AC-010: remove_tag_from_task returns False when V2 not configured."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_task = {"id": "task123", "projectId": "project456", "title": "Test", "tags": ["work"]}

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")
            result = await client.remove_tag_from_task(mock_task, "work")

            assert result is False

    @pytest.mark.asyncio
    async def test_remove_tag_from_task_returns_true_if_tag_not_present(self):
        """AC-010: remove_tag_from_task returns True if tag not present (idempotent)."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_task = {
            "id": "task123",
            "projectId": "project456",
            "title": "Test Task",
            "tags": ["urgent"],  # "work" not present
        }

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        # Should return True without making API call
        result = await client.remove_tag_from_task(mock_task, "work")

        assert result is True

    @pytest.mark.asyncio
    async def test_remove_tag_from_task_returns_false_on_error(self):
        """AC-010: remove_tag_from_task returns False on V2 API error."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_task = {"id": "task123", "projectId": "project456", "title": "Test", "tags": ["work"]}

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_v2:
            mock_v2.return_value = None  # API error

            result = await client.remove_tag_from_task(mock_task, "work")

            assert result is False


class TestSearchTasks:
    """Tests for search_tasks functionality (AC-011)."""

    @pytest.mark.asyncio
    async def test_search_tasks_returns_matching_tasks(self):
        """AC-011: search_tasks returns tasks matching the query."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_tasks = [
            {"id": "1", "title": "Buy groceries", "content": "milk, eggs"},
            {"id": "2", "title": "Call dentist", "content": "schedule appointment"},
            {"id": "3", "title": "Review code", "content": "check pull request"},
        ]

        client = AsyncTickTickClient(access_token="test_token")

        with patch.object(client, "_get_all_open_tasks", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_tasks

            results = await client.search_tasks("groceries")

            assert len(results) == 1
            assert results[0]["title"] == "Buy groceries"

    @pytest.mark.asyncio
    async def test_search_tasks_searches_content_too(self):
        """AC-011: search_tasks searches in content as well as title."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_tasks = [
            {"id": "1", "title": "Shopping", "content": "buy milk and eggs"},
            {"id": "2", "title": "Cooking", "content": "make dinner"},
        ]

        client = AsyncTickTickClient(access_token="test_token")

        with patch.object(client, "_get_all_open_tasks", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_tasks

            results = await client.search_tasks("milk")

            assert len(results) == 1
            assert results[0]["title"] == "Shopping"

    @pytest.mark.asyncio
    async def test_search_tasks_case_insensitive(self):
        """AC-011: search_tasks is case insensitive."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_tasks = [
            {"id": "1", "title": "Buy GROCERIES", "content": ""},
        ]

        client = AsyncTickTickClient(access_token="test_token")

        with patch.object(client, "_get_all_open_tasks", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_tasks

            results = await client.search_tasks("groceries")

            assert len(results) == 1

    @pytest.mark.asyncio
    async def test_search_tasks_works_without_v2(self):
        """AC-011: search_tasks uses V1 only and needs no V2 credentials."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")

            with patch.object(client, "_get_all_open_tasks", new_callable=AsyncMock) as mock_get:
                mock_get.return_value = [{"id": "1", "title": "Test task"}]

                results = await client.search_tasks("test")

                assert len(results) == 1

    @pytest.mark.asyncio
    async def test_search_tasks_searches_checklist_items(self):
        """AC-011: search_tasks matches checklist item titles."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_tasks = [
            {"id": "1", "title": "Packliste", "items": [{"title": "Sonnenzelt"}]},
            {"id": "2", "title": "Other", "content": None, "items": None},
        ]

        client = AsyncTickTickClient(access_token="test_token")

        with patch.object(client, "_get_all_open_tasks", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_tasks

            results = await client.search_tasks("sonnenzelt")

            assert [r["id"] for r in results] == ["1"]

    @pytest.mark.asyncio
    async def test_get_all_open_tasks_includes_inbox(self):
        """AC-011: the V1 "inbox" alias adds Inbox tasks to the search scope."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")

        with patch.object(client, "list_tasks", new_callable=AsyncMock) as mock_list, \
                patch.object(client, "_request", new_callable=AsyncMock) as mock_request:
            mock_list.return_value = [{"id": "1", "title": "A", "_project_name": "Privat"}]
            mock_request.return_value = {"tasks": [{"id": "2", "title": "B"}]}

            tasks = await client._get_all_open_tasks()

            mock_request.assert_called_once_with("GET", "/project/inbox/data")
            assert [t["_project_name"] for t in tasks] == ["Privat", "Inbox"]

    @pytest.mark.asyncio
    async def test_search_tasks_returns_empty_for_no_matches(self):
        """AC-011: search_tasks returns empty list when no matches."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_tasks = [
            {"id": "1", "title": "Buy groceries", "content": ""},
        ]

        client = AsyncTickTickClient(access_token="test_token")

        with patch.object(client, "_get_all_open_tasks", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_tasks

            results = await client.search_tasks("xyz123")

            assert results == []


class TestCreateProject:
    """Tests for create_project V2 API method (AC-001)."""

    @pytest.mark.asyncio
    async def test_create_project_calls_v2_post_endpoint(self):
        """AC-001: create_project sends POST to V2 /project endpoint."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_project = {
            "id": "proj_new",
            "name": "New Project",
            "color": "#FF6347",
            "viewMode": "list",
        }

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_project

            result = await client.create_project(name="New Project")

            mock_request.assert_called_once()
            call_args = mock_request.call_args
            assert call_args[0][0] == "POST"
            assert call_args[0][1] == "/project"

    @pytest.mark.asyncio
    async def test_create_project_sends_name_color_viewmode(self):
        """AC-001: create_project sends name, color, and viewMode in payload."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = {"id": "proj_new", "name": "Work"}

            await client.create_project(
                name="Work", color="#FF6347", view_mode="kanban"
            )

            call_args = mock_request.call_args
            json_payload = call_args[1]["json"]
            assert json_payload["name"] == "Work"
            assert json_payload["color"] == "#FF6347"
            assert json_payload["viewMode"] == "kanban"

    @pytest.mark.asyncio
    async def test_create_project_returns_none_without_v2(self):
        """AC-001: create_project returns None when V2 session not available."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")
            result = await client.create_project(name="Test")

            assert result is None

    @pytest.mark.asyncio
    async def test_create_project_returns_parsed_response(self):
        """AC-001: create_project returns parsed JSON response on success."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        mock_project = {
            "id": "proj_abc",
            "name": "My Project",
            "color": "#0000FF",
            "viewMode": "list",
            "modifiedTime": "2026-02-10T12:00:00+0000",
        }

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_project

            result = await client.create_project(name="My Project", color="#0000FF")

            assert result is not None
            assert result["id"] == "proj_abc"
            assert result["name"] == "My Project"
            assert result["color"] == "#0000FF"

    @pytest.mark.asyncio
    async def test_create_project_optional_params_excluded_when_none(self):
        """AC-001: create_project excludes optional params when not provided."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = {"id": "proj_new", "name": "Simple"}

            await client.create_project(name="Simple")

            call_args = mock_request.call_args
            json_payload = call_args[1]["json"]
            assert json_payload["name"] == "Simple"
            assert "color" not in json_payload
            assert "viewMode" not in json_payload


class TestDeleteProject:
    """Tests for delete_project V2 API method (AC-007)."""

    @pytest.mark.asyncio
    async def test_delete_project_calls_v2_delete_endpoint(self):
        """AC-007: delete_project sends DELETE to V2 /project/{projectId}."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = {}

            result = await client.delete_project(project_id="proj123")

            mock_request.assert_called_once()
            call_args = mock_request.call_args
            assert call_args[0][0] == "DELETE"
            assert call_args[0][1] == "/project/proj123"

    @pytest.mark.asyncio
    async def test_delete_project_returns_none_without_v2(self):
        """AC-007: delete_project returns None when V2 session not available."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.dict(os.environ, {}, clear=True):
            client = AsyncTickTickClient(access_token="test_token")
            result = await client.delete_project(project_id="proj123")

            assert result is None

    @pytest.mark.asyncio
    async def test_delete_project_returns_response(self):
        """AC-007: delete_project returns parsed response on success."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        client._v2_token = "fake_token"

        with patch.object(client, "_v2_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = {}

            result = await client.delete_project(project_id="proj123")

            assert result is not None

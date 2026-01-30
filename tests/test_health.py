"""Tests for the health check endpoint (AC-006)."""

import threading
import time

import httpx
import pytest


class TestHealthEndpoint:
    """Test suite for the health check HTTP endpoint."""

    def test_health_endpoint_returns_ok_status(self):
        """AC-006: Health endpoint returns {"status": "ok"} with 200 OK."""
        from ticktick_mcp_py.health import start_health_server, stop_health_server

        # Start the health server on a test port
        port = 18080
        start_health_server(port=port)

        try:
            # Give the server a moment to start
            time.sleep(0.1)

            # Make request to health endpoint
            response = httpx.get(f"http://localhost:{port}/health")

            # Verify response
            assert response.status_code == 200
            assert response.json() == {"status": "ok"}
        finally:
            stop_health_server()

    def test_health_endpoint_returns_json_content_type(self):
        """Health endpoint returns application/json content type."""
        from ticktick_mcp_py.health import start_health_server, stop_health_server

        port = 18081
        start_health_server(port=port)

        try:
            time.sleep(0.1)
            response = httpx.get(f"http://localhost:{port}/health")
            assert "application/json" in response.headers.get("content-type", "")
        finally:
            stop_health_server()

    def test_health_endpoint_does_not_require_authentication(self):
        """AC-006: Health endpoint works without any authentication headers."""
        from ticktick_mcp_py.health import start_health_server, stop_health_server

        port = 18082
        start_health_server(port=port)

        try:
            time.sleep(0.1)
            # Request without any auth headers
            response = httpx.get(
                f"http://localhost:{port}/health",
                headers={},  # Explicitly no headers
            )
            assert response.status_code == 200
        finally:
            stop_health_server()

    def test_unknown_path_returns_404(self):
        """Unknown paths return 404."""
        from ticktick_mcp_py.health import start_health_server, stop_health_server

        port = 18083
        start_health_server(port=port)

        try:
            time.sleep(0.1)
            response = httpx.get(f"http://localhost:{port}/unknown")
            assert response.status_code == 404
        finally:
            stop_health_server()

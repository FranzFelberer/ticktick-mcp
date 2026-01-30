"""Health check HTTP server for Docker container monitoring.

This module provides a simple HTTP server that exposes a /health endpoint
for container orchestration and load balancer health checks.
"""

import json
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional

# Global server instance for shutdown
_server: Optional[HTTPServer] = None
_server_thread: Optional[threading.Thread] = None


class HealthHandler(BaseHTTPRequestHandler):
    """HTTP request handler for health check endpoint."""

    def do_GET(self) -> None:
        """Handle GET requests."""
        if self.path == "/health":
            self._send_health_response()
        else:
            self._send_not_found()

    def _send_health_response(self) -> None:
        """Send a healthy status response."""
        response = {"status": "ok"}
        body = json.dumps(response).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_not_found(self) -> None:
        """Send a 404 response."""
        self.send_response(404)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Not Found")

    def log_message(self, format: str, *args) -> None:
        """Suppress default logging to avoid noise."""
        pass


def start_health_server(port: int = 8080) -> None:
    """Start the health check HTTP server in a background thread.

    Args:
        port: The port to listen on (default: 8080).
    """
    global _server, _server_thread

    _server = HTTPServer(("0.0.0.0", port), HealthHandler)
    _server_thread = threading.Thread(target=_server.serve_forever, daemon=True)
    _server_thread.start()


def stop_health_server() -> None:
    """Stop the health check HTTP server."""
    global _server, _server_thread

    if _server:
        _server.shutdown()
        _server = None

    if _server_thread:
        _server_thread.join(timeout=1.0)
        _server_thread = None

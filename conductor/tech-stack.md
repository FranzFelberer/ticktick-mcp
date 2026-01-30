# Technology Stack: TickTick MCP Server

## Overview

This document defines the technology choices for the TickTick MCP Server project. Any changes to this stack must be documented here before implementation.

## Core Technologies

### Language
- **Python 3.10+**
  - Modern Python with type hints support
  - Async/await for non-blocking operations
  - Wide ecosystem for API integrations

### Framework
- **MCP (Model Context Protocol)**
  - Package: `mcp[cli]>=1.0.0`
  - Using `FastMCP` for simplified tool registration
  - Enables integration with AI assistants (Claude, Gemini, etc.)

### HTTP Client
- **requests**
  - Synchronous HTTP client for TickTick API calls
  - Simple, well-documented, widely used

### Authentication
- **ticktick-py>=2.0.0**
  - OAuth2 authentication with TickTick
  - Token caching and refresh handling
  - Redirect URI: `http://localhost:8080`

### Configuration
- **python-dotenv>=1.0.0**
  - Environment variable management
  - `.env` file support for local development
  - Keeps secrets out of source code

## Build & Package Management

### Build System
- **Hatchling**
  - Modern Python build backend
  - Configured via `pyproject.toml`
  - Wheel package target: `src/ticktick_mcp_py`

### Package Manager
- **uv**
  - Fast Python package installer
  - Used for installation: `uv pip install -e .`
  - Used for running: `uv run ticktick-mcp`

## Project Structure

```
ticktick/
├── src/
│   └── ticktick_mcp_py/
│       ├── server.py       # Main MCP server implementation
│       ├── config.py       # Configuration management
│       └── health.py       # Health check HTTP server
├── tests/                  # Test suite
├── conductor/              # Conductor workflow files
├── Dockerfile              # Docker image configuration
├── docker-compose.yml      # Docker Compose deployment
├── pyproject.toml          # Project configuration
├── .env                    # Environment variables (not in git)
├── .env.example            # Environment template
├── .token-oauth            # OAuth token cache (not in git)
└── README.md
```

## Deployment

### Local Installation
```bash
uv pip install -e .
uv run ticktick-mcp
```

### Docker Deployment
- **Base Image:** `python:3.12-slim`
- **Deployment Target:** Personal cloud infrastructure (VPS, home server)
- **Health Check Port:** 8080 (configurable via HEALTH_PORT)
- **Token Persistence:** Volume mount at /app/data

## Environment Variables

| Variable | Description |
|----------|-------------|
| `TICKTICK_CLIENT_ID` | OAuth2 client ID from TickTick Developer Center |
| `TICKTICK_CLIENT_SECRET` | OAuth2 client secret |
| `TOKEN_CACHE_PATH` | Path to OAuth token file (default: .token-oauth) |
| `HEALTH_PORT` | Health check endpoint port (default: 8080) |

## Testing

- **Framework:** `pytest`
- **Coverage:** `pytest-cov`
- **Target:** >80% code coverage

## Code Quality (Planned)

- **Linter:** `ruff`
- **Type Checking:** `mypy`
- **Formatter:** `ruff format`

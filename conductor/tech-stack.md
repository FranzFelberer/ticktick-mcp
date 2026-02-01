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
- **httpx>=0.27.0**
  - Async HTTP client for TickTick API calls
  - Drop-in replacement for `requests` with async support
  - HTTP/2 support, modern API, fully typed
  - Used with `AsyncClient` for non-blocking operations

### Data Validation
- **pydantic>=2.0.0**
  - Data validation and serialization
  - Type-safe models for Task, Project, Subtask
  - Automatic JSON serialization/deserialization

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
│       ├── server.py       # MCP tool definitions only
│       ├── client.py       # AsyncTickTickClient (Singleton)
│       ├── models.py       # Pydantic models (Task, Project, Subtask)
│       ├── utils.py        # Utility functions (dates, matching, errors)
│       ├── filters.py      # Task filtering (priority, due, status)
│       ├── gtd.py          # GTD classification functions
│       ├── config.py       # Configuration management
│       └── health.py       # Health check HTTP server
├── tests/                  # Test suite
│   ├── test_server.py      # MCP tool tests
│   ├── test_client.py      # Client tests
│   ├── test_models.py      # Model tests
│   ├── test_utils.py       # Utility tests
│   ├── test_filters.py     # Filter tests
│   └── test_gtd.py         # GTD tests
├── conductor/              # Conductor workflow files
├── pyproject.toml          # Project configuration
├── .env                    # Environment variables (not in git)
├── .env.example            # Environment template
├── .token-oauth            # OAuth token cache (not in git)
└── README.md
```

### Module Responsibilities

| Module | Responsibility |
|--------|----------------|
| `server.py` | MCP tool definitions, delegates to client |
| `client.py` | Async HTTP client (Singleton), API calls |
| `models.py` | Pydantic models for type safety |
| `utils.py` | Date formatting, fuzzy matching, error handling |
| `filters.py` | Task filtering by priority, due date, status |
| `gtd.py` | GTD classification (engaged, next, someday, weekly review) |
| `config.py` | Environment variables, credentials |
| `health.py` | Health check endpoint |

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
| `TICKTICK_USERNAME` | (Optional) Username for V2 API - enables completed tasks, inbox, tags, search |
| `TICKTICK_PASSWORD` | (Optional) Password for V2 API - required together with username |

## Testing

- **Framework:** `pytest`
- **Coverage:** `pytest-cov`
- **Target:** >80% code coverage

## Code Quality (Planned)

- **Linter:** `ruff`
- **Type Checking:** `mypy`
- **Formatter:** `ruff format`

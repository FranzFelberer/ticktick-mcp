# Spec: Create Project

## Problem
The TickTick MCP server currently only supports listing projects (read-only via V1 API). Users cannot create new projects through the MCP interface and must switch to the TickTick app to do so. This breaks the conversational workflow and reduces productivity. The V2 API supports project creation, and our codebase already has V2 infrastructure in place.

## Requirements
- Add a `create_project` client method to `AsyncTickTickClient` using the V2 API
- Add a `create_project` MCP tool to `server.py`
- Accept project name (required), color (optional), and view mode (optional)
- Check for duplicate project names before creating; return existing project if found
- Return full project details (name, ID, color, view mode, creation date) on success
- Show a helpful error message when V2 credentials are not configured (consistent with existing V2 tools)
- Follow existing code patterns (async, error handling, test structure)

## Acceptance Criteria

- [ ] **AC-001**: `create_project` client method sends `POST` request to V2 API `/project` endpoint with name, color, and view mode fields
- [ ] **AC-002**: `create_project` MCP tool accepts `name` (required), `color` (optional, hex string), and `view_mode` (optional, one of: list, kanban, timeline) parameters
- [ ] **AC-003**: When a project with the same name already exists, the tool returns the existing project instead of creating a duplicate
- [ ] **AC-004**: On success, the tool returns full project details: name, ID, color, view mode, and creation date
- [ ] **AC-005**: When V2 credentials are not configured, the tool returns a user-friendly message explaining how to enable the feature (using existing `v2_not_configured_message` pattern)
- [ ] **AC-006**: All new code has unit tests with >80% coverage, following existing test patterns (AsyncMock, pytest)

## Out of Scope
- Updating existing projects
- Deleting projects
- Project archiving or sharing settings
- V1 API fallback for project creation

## Status
- **Created**: 2026-02-10
- **Approved**: 2026-02-10
- **Implemented**: 2026-02-10
- **Verified**: 2026-02-10

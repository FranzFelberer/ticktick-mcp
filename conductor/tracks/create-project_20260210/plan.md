# Plan: Create Project

## Phase 1: Client Layer - V2 Create Project Method [checkpoint: 0c80e5a]

- [x] Task 1: Write failing tests for `create_project` client method (AC-001) f6c379f
  - [ ] Test successful project creation via V2 API POST `/project`
  - [ ] Test request payload includes name, color, and viewMode fields
  - [ ] Test returns None when V2 session is not available
  - [ ] Test returns parsed JSON response on success

- [x] Task 2: Implement `create_project` method in `AsyncTickTickClient` (AC-001) f6c379f
  - [ ] Add `async def create_project(self, name, color, view_mode)` to client.py
  - [ ] Use `_v2_request("POST", "/project", json=payload)` pattern
  - [ ] Return project dict on success, None if V2 not available

- [x] Task: Conductor - User Manual Verification 'Client Layer' (Protocol in workflow.md) 0c80e5a

## Phase 2: Server Layer - MCP Tool [checkpoint: ee51746]

- [x] Task 3: Write failing tests for `create_project` MCP tool (AC-002, AC-003, AC-004, AC-005) 00d2906
  - [ ] Test tool accepts `name` (required), `color` (optional), `view_mode` (optional) parameters
  - [ ] Test duplicate detection: returns existing project when name matches
  - [ ] Test successful creation returns full details (name, ID, color, view mode, creation date)
  - [ ] Test V2 not configured returns helpful error message
  - [ ] Test invalid view_mode value is rejected

- [x] Task 4: Implement `create_project` MCP tool in server.py (AC-002, AC-003, AC-004, AC-005) 00d2906
  - [ ] Add `@mcp.tool() async def create_project(name, color, view_mode)` to server.py
  - [ ] Check V2 session availability, return `v2_not_configured_message` if not available (AC-005)
  - [ ] Fetch existing projects via `client.list_projects()`, check for duplicate name (AC-003)
  - [ ] Call `client.create_project()` and format full response (AC-004)
  - [ ] Validate `view_mode` parameter against allowed values (AC-002)

- [x] Task: Conductor - User Manual Verification 'Server Layer' (Protocol in workflow.md) ee51746

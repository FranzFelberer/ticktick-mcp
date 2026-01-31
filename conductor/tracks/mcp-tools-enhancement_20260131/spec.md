# Spec: MCP Tools Enhancement

## Problem

The current TickTick MCP server exposes only basic task management capabilities, leaving many Official Open API features unused. Users cannot set reminders, create subtasks, specify exact times (only dates), or look up tasks by ID. This limits the usefulness of AI-assisted task management and forces users to switch to the TickTick app for common operations.

## Requirements

### Phase 1: Full Open API Implementation (User-Facing Features)
- Enable reminder management on tasks
- Enable subtask/checklist creation and management
- Support specific times (not just dates) for start and due dates
- Properly distinguish between start date and due date
- Support timezone specification
- Support all-day task flag

### Phase 2: Developer Experience Improvements
- Add task lookup by ID (direct retrieval without searching by title)
- Improve task matching (fuzzy matching, partial matches)
- Richer output formatting (show reminders, subtasks, times in list output)
- Better error handling with retry logic and informative messages

### Phase 3: V2 API Investigation
- Investigate undocumented V2 API for: tags, search, move task, completed tasks
- Document findings and feasibility
- Implement if stable and reliable

## Acceptance Criteria

### Phase 1: Open API Features
- [ ] **AC-001**: `create_task` accepts `reminders` parameter (list of trigger strings, e.g., `["TRIGGER:PT0S", "TRIGGER:P0DT1H0M0S"]`)
- [ ] **AC-002**: `create_task` accepts `items` parameter for subtasks (list of `{title, status?, sortOrder?}`)
- [ ] **AC-003**: `create_task` accepts `start_date` and `due_date` as separate parameters with optional time component (format: `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SS`)
- [ ] **AC-004**: `create_task` accepts `time_zone` parameter (e.g., "America/Los_Angeles")
- [ ] **AC-005**: `create_task` accepts `all_day` boolean parameter
- [ ] **AC-006**: `update_task` supports modifying reminders, subtasks, dates/times, timezone, and all-day flag
- [ ] **AC-007**: New tool `get_task` retrieves a single task by project name/ID and task ID
- [ ] **AC-008**: New tool `add_subtask` adds a subtask to an existing task
- [ ] **AC-009**: New tool `complete_subtask` marks a subtask as complete

### Phase 2: Developer Experience
- [ ] **AC-010**: All task-related tools accept optional `task_id` parameter for direct lookup (bypassing title search)
- [ ] **AC-011**: Task matching uses fuzzy/partial matching with configurable strictness
- [ ] **AC-012**: `list_tasks` output includes reminders, subtasks count, and formatted times
- [ ] **AC-013**: All API errors return informative messages with suggested actions
- [ ] **AC-014**: API calls implement retry logic (max 3 attempts) for transient failures

### Phase 3: V2 API (Investigation)
- [ ] **AC-015**: Document V2 API authentication method and stability assessment
- [ ] **AC-016**: Document available V2 endpoints for tags, search, move, completed tasks
- [ ] **AC-017**: If feasible, implement `search_tasks` tool using V2 API
- [ ] **AC-018**: If feasible, implement `list_completed_tasks` tool using V2 API
- [ ] **AC-019**: If feasible, implement tag-related tools using V2 API

## Out of Scope

- Multi-user/team features (shared projects, assignments)
- Habit tracking integration
- Focus/Pomodoro timer integration
- Calendar synchronization
- Mobile-specific features
- Breaking changes to existing tool signatures (backward compatibility maintained)

## Status

- **Created**: 2026-01-31
- **Approved**: 2026-01-31
- **Implemented**: pending
- **Verified**: pending

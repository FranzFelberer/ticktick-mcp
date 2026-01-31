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

### Phase 1: Open API Features [COMPLETE]
- [x] **AC-001**: `create_task` accepts `reminders` parameter (list of trigger strings, e.g., `["TRIGGER:PT0S", "TRIGGER:P0DT1H0M0S"]`)
- [x] **AC-002**: `create_task` accepts `items` parameter for subtasks (list of `{title, status?, sortOrder?}`)
- [x] **AC-003**: `create_task` accepts `start_date` and `due_date` as separate parameters with optional time component (format: `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SS`)
- [x] **AC-004**: `create_task` accepts `time_zone` parameter (e.g., "America/Los_Angeles")
- [x] **AC-005**: `create_task` accepts `all_day` boolean parameter
- [x] **AC-006**: `update_task` supports modifying reminders, subtasks, dates/times, timezone, and all-day flag
- [x] **AC-007**: New tool `get_task` retrieves a single task by project name/ID and task ID
- [x] **AC-008**: New tool `add_subtask` adds a subtask to an existing task
- [x] **AC-009**: New tool `complete_subtask` marks a subtask as complete

### Phase 2: Developer Experience [COMPLETE]
- [x] **AC-010**: All task-related tools accept optional `task_id` parameter for direct lookup (bypassing title search)
- [x] **AC-011**: Task matching uses fuzzy/partial matching with configurable strictness
- [x] **AC-012**: `list_tasks` output includes reminders, subtasks count, and formatted times
- [x] **AC-013**: All API errors return informative messages with suggested actions
- [x] **AC-014**: API calls implement retry logic (max 3 attempts) for transient failures

### Phase 3: V2 API (Investigation)
- [x] **AC-015**: Document V2 API authentication method and stability assessment ✓ (Session-based, HIGH risk)
- [x] **AC-016**: Document available V2 endpoints for tags, search, move, completed tasks ✓ (See v2-api-investigation.md)
- [~] **AC-017**: If feasible, implement `search_tasks` tool using V2 API → NOT FEASIBLE (V1 only, use fuzzy matching)
- [~] **AC-018**: If feasible, implement `list_completed_tasks` tool using V2 API → NOT FEASIBLE (V1 only)
- [~] **AC-019**: If feasible, implement tag-related tools using V2 API → NOT FEASIBLE (V1 only)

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
- **Phase 1 Complete**: 2026-01-31 (checkpoint: ff85d04)
- **Phase 2 Complete**: 2026-01-31 (checkpoint: d2c9c46)
- **Phase 3 Complete**: 2026-01-31 (investigation only - V2 features NOT FEASIBLE)
- **Verified**: Phase 1 ✓, Phase 2 ✓, Phase 3 ✓ (investigation verified)

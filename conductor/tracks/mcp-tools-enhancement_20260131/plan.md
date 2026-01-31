# Plan: MCP Tools Enhancement

## Phase 1: Open API Features - Core Task Enhancements [checkpoint: ff85d04]

### Task 1.1: Enhance create_task with reminders support (AC-001) [f5f658e]
- [x] Write failing tests for create_task with reminders parameter
- [x] Implement reminders parameter in create_task tool
- [x] Verify tests pass and coverage >80%

### Task 1.2: Enhance create_task with subtasks support (AC-002) [c80e475]
- [x] Write failing tests for create_task with items/subtasks parameter
- [x] Implement items parameter in create_task tool
- [x] Verify tests pass and coverage >80%

### Task 1.3: Implement proper date/time handling (AC-003, AC-004, AC-005) [94a0434]
- [x] Write failing tests for start_date, due_date, time_zone, and all_day parameters
- [x] Refactor create_task to use separate start_date and due_date parameters
- [x] Add time_zone parameter support
- [x] Add all_day boolean parameter support
- [x] Support both date-only (YYYY-MM-DD) and datetime (YYYY-MM-DDTHH:MM:SS) formats
- [x] Verify tests pass and coverage >80%

### Task 1.4: Enhance update_task with new parameters (AC-006) [d4c56c2]
- [x] Write failing tests for update_task with reminders, subtasks, dates, timezone, all_day
- [x] Implement all new parameters in update_task tool
- [x] Verify tests pass and coverage >80%

### Task 1.5: Implement get_task tool (AC-007) [a8399d3]
- [x] Write failing tests for get_task by project and task ID
- [x] Add get_task method to TickTickOpenAPIClient
- [x] Implement get_task MCP tool
- [x] Verify tests pass and coverage >80%

### Task 1.6: Implement subtask management tools (AC-008, AC-009) [68ca13e]
- [x] Write failing tests for add_subtask and complete_subtask tools
- [x] Implement add_subtask tool (adds subtask to existing task via update)
- [x] Implement complete_subtask tool (marks subtask complete via update)
- [x] Verify tests pass and coverage >80%

### Task 1.7: Conductor - User Manual Verification 'Phase 1' (Protocol in workflow.md) [ff85d04]
- [x] Automated tests passed (43/43)
- [x] Manual verification completed
- [x] User confirmed: "yes"

---

## Phase 2: Developer Experience Improvements [checkpoint: d2c9c46]

### Task 2.1: Add task_id direct lookup support (AC-010) [476f7e9]
- [x] Write failing tests for task lookup by ID
- [x] Add optional task_id parameter to update_task, complete_task, delete_task
- [x] Implement direct ID lookup path (bypass title search when ID provided)
- [x] Verify tests pass and coverage >80%

### Task 2.2: Implement fuzzy/partial task matching (AC-011) [eee21d9]
- [x] Write failing tests for fuzzy matching scenarios
- [x] Implement fuzzy matching algorithm for task title search
- [x] Add match_mode parameter (exact, partial, fuzzy) with sensible default
- [x] Verify tests pass and coverage >80%

### Task 2.3: Enhance list_tasks output formatting (AC-012) [2a83d22]
- [x] Write failing tests for enhanced output format
- [x] Update list_tasks to show reminders info (count or next reminder)
- [x] Update list_tasks to show subtasks count and completion status
- [x] Update list_tasks to show formatted times (not just dates)
- [x] Verify tests pass and coverage >80%

### Task 2.4: Implement better error handling (AC-013, AC-014)
- [x] Write failing tests for error scenarios and retry logic
- [x] Create format_api_error function with informative messages
- [x] Implement call_with_retry helper function (max 3 attempts, exponential backoff)
- [x] Add suggested actions to error messages
- [x] Verify tests pass and coverage >80%

### Task 2.5: Conductor - User Manual Verification 'Phase 2' (Protocol in workflow.md) [d2c9c46]
- [x] Automated tests passed (65/65, 80% coverage)
- [x] Manual verification completed (fuzzy matching, enhanced output)
- [x] User confirmed: "yes"

---

## Phase 3: V2 API Investigation [checkpoint: a7d27ef] [INVESTIGATION COMPLETE]

### Task 3.1: Investigate V2 API authentication (AC-015) [COMPLETE]
- [x] Research V2 API session-based authentication method
- [x] Document authentication flow and token management
- [x] Assess stability and risk of using undocumented API
- [x] Create investigation report in conductor/tracks/mcp-tools-enhancement_20260131/v2-api-investigation.md

**Findings:** V2 API uses username/password session auth (incompatible with OAuth2). Requires storing user passwords - HIGH security risk. Recommendation: Stay with V1 only.

### Task 3.2: Document V2 API endpoints (AC-016) [COMPLETE]
- [x] Investigate and document batch endpoint (`/api/v2/batch/check/0`) for Inbox ID retrieval
- [x] Investigate and document tags endpoints
- [x] Investigate and document search endpoint
- [x] Investigate and document move task endpoint
- [x] Investigate and document completed tasks endpoint
- [x] Update investigation report with findings

**Documented in:** v2-api-investigation.md Appendix A

### Task 3.3: Implement Inbox project support if feasible (AC-016) [NOT FEASIBLE - V1]
- [x] Evaluate feasibility based on V2 API investigation
- [ ] ~~If feasible: Get inbox ID via batch endpoint during initialization~~
- [ ] ~~If feasible: Support "Inbox" as valid project name mapping to inbox ID~~
- [x] If not feasible: Document limitation (Open API does not expose Inbox)

**Decision:** NOT FEASIBLE with V1 API. Inbox ID is only available via V2 batch endpoint which requires username/password authentication (security risk). **Workaround:** Users should use named projects (e.g., "Privat") instead of Inbox.

### Task 3.4: Implement search_tasks if feasible (AC-017) [NOT FEASIBLE - V1]
- [x] Evaluate feasibility based on investigation
- [ ] ~~If feasible: Write failing tests for search_tasks~~
- [ ] ~~If feasible: Implement search_tasks tool~~
- [x] If not feasible: Document limitations and alternatives

**Decision:** NOT FEASIBLE with V1 API. V2 search requires session auth. **Alternative:** Use `list_tasks()` to get all tasks, then filter client-side by title using fuzzy matching (already implemented in Phase 2).

### Task 3.5: Implement list_completed_tasks if feasible (AC-018) [NOT FEASIBLE - V1]
- [x] Evaluate feasibility based on investigation
- [ ] ~~If feasible: Write failing tests for list_completed_tasks~~
- [ ] ~~If feasible: Implement list_completed_tasks tool~~
- [x] If not feasible: Document limitations and alternatives

**Decision:** NOT FEASIBLE with V1 API. Completed tasks endpoint (`/api/v2/project/all/completedInAll/`) requires V2 session auth. **Alternative:** Track task completion client-side or check `status=2` on tasks returned from `get_task()`.

### Task 3.6: Implement tag tools if feasible (AC-019) [NOT FEASIBLE - V1]
- [x] Evaluate feasibility based on investigation
- [ ] ~~If feasible: Write failing tests for tag tools (add_tag, list_tags, etc.)~~
- [ ] ~~If feasible: Implement tag management tools~~
- [x] If not feasible: Document limitations and alternatives

**Decision:** NOT FEASIBLE with V1 API. Tag endpoints (`/api/v2/batch/tag`, etc.) require V2 session auth. **Alternative:** Users can manually manage tags in TickTick UI or store tag-like info in task content/description.

### Task 3.7: Conductor - User Manual Verification 'Phase 3' (Protocol in workflow.md) [VERIFIED]
- [x] V2 API investigation complete
- [x] All V2-dependent features evaluated and documented as NOT FEASIBLE
- [x] Security risks documented (requires storing user passwords)
- [x] Workarounds documented for each limitation
- [x] User confirmed: "approved"

---

## Documentation

### Task D.1: Update README with new tools [463c714]
- [x] Document all new MCP tools and parameters
- [x] Add usage examples for reminders, subtasks, date/time
- [x] Document V1 API limitations with link to investigation report

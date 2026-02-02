# Plan: V2 API Support

## Phase 1: V2 Authentication Infrastructure [checkpoint: 17022d9]

### Task 1.1: Add V2 environment variables (AC-001) [eb33fa6]
- [x] Update `.env.example` with `TICKTICK_USERNAME` and `TICKTICK_PASSWORD`
- [x] Update `tech-stack.md` with new environment variables
- [x] Add V2 credential loading to config

### Task 1.2: Implement V2 session login (AC-002) [6dc1d87]
- [x] Write failing tests for V2 login (session creation, cookie handling)
- [x] Implement `_v2_login()` method in `AsyncTickTickClient`
- [x] Implement session caching (reuse session across calls)
- [x] Implement `x-device` header generation
- [x] Verify tests pass and coverage >80%

### Task 1.3: Implement graceful degradation (AC-003) [2d8e47b]
- [x] Write failing tests for missing V2 credentials scenarios
- [x] Implement `_has_v2_credentials()` check
- [x] Implement `_v2_not_configured_response()` helper
- [x] Verify tests pass and coverage >80%

### Task 1.4: Conductor - User Manual Verification 'Phase 1' (Protocol in workflow.md) [17022d9]
- [x] Automated tests passed (250/250, 88% coverage)
- [x] Manual verification completed
- [x] User confirmed: "ja"

---

## Phase 2: Completed Tasks [checkpoint: 132f2e5]

### Task 2.1: Implement list completed tasks (AC-004) [1466af3]
- [x] Write failing tests for `list_tasks(status="completed")`
- [x] Implement V2 endpoint call to `/api/v2/project/all/completedInAll/`
- [x] Integrate with existing `list_tasks` tool (route to V2 when status=completed)
- [x] Verify tests pass and coverage >80%

### Task 2.2: Implement update completed task (AC-005) [7ca6c26]
- [x] Write failing tests for `update_completed_task()`
- [x] Implement V2 endpoint call to `/api/v2/task/{id}`
- [x] Support updating completedTime, title, and other fields
- [x] Verify tests pass and coverage >80%

### Task 2.3: Implement sort completed tasks (AC-006) [71e1d9b]
- [x] Write failing tests for `sort_completed_tasks(project_name)`
- [x] Port sorting logic from cronjob-ticktick (`calculate_timestamps`, `is_already_sorted`)
- [x] Implement as MCP tool
- [x] Verify tests pass and coverage >80%

### Task 2.4: Conductor - User Manual Verification 'Phase 2' (Protocol in workflow.md) [132f2e5]
- [x] Automated tests passed (262/262, 85% coverage)
- [x] Manual verification completed
- [x] User confirmed: "yes"

---

## Phase 3: Inbox Support [checkpoint: 68a4083]

### Task 3.1: Implement Inbox ID resolution (AC-007) [de78e43]
- [x] Write failing tests for Inbox project resolution
- [x] Implement V2 batch endpoint call to get Inbox ID
- [x] Cache Inbox ID after first resolution
- [x] Integrate with `list_tasks(project_name="Inbox")`
- [x] Verify tests pass and coverage >80%

### Task 3.2: Conductor - User Manual Verification 'Phase 3' (Protocol in workflow.md) [68a4083]
- [x] Automated tests passed (273/273, 86% coverage)
- [x] Manual verification completed (Inbox listing works)
- [x] User confirmed: "yes"

---

## Phase 4: Tags [checkpoint: 39ddc4f]

### Task 4.1: Implement list tags (AC-008) [838e2b5]
- [x] Write failing tests for `list_tags()`
- [x] Implement V2 endpoint call to `/api/v2/tags`
- [x] Implement as MCP tool
- [x] Verify tests pass and coverage >80%

### Task 4.2: Implement add tag (AC-009) [bd2ec0e]
- [x] Write failing tests for `add_tag(task_title, tag_name)`
- [x] Implement V2 endpoint call to add tag to task
- [x] Implement as MCP tool
- [x] Verify tests pass and coverage >80%

### Task 4.3: Implement remove tag (AC-010) [2652e00]
- [x] Write failing tests for `remove_tag(task_title, tag_name)`
- [x] Implement V2 endpoint call to remove tag from task
- [x] Implement as MCP tool
- [x] Verify tests pass and coverage >80%

### Task 4.4: Conductor - User Manual Verification 'Phase 4' (Protocol in workflow.md) [39ddc4f]
- [x] Automated tests passed (293/293, 86% coverage)
- [x] Manual verification completed (list_tags works)
- [x] User confirmed: "yes"

---

## Phase 5: Search [checkpoint: 0108345]

### Task 5.1: Implement search tasks (AC-011) [860136a]
- [x] Write failing tests for `search_tasks(query)`
- [x] Implement V2 search (client-side filtering via batch endpoint)
- [x] Implement as MCP tool
- [x] Verify tests pass and coverage >80%

### Task 5.2: Conductor - User Manual Verification 'Phase 5' (Protocol in workflow.md) [0108345]
- [x] Automated tests passed (301/301, 85% coverage)
- [x] Manual verification completed (search works via API test)
- [x] User confirmed: "yes"

---

## Phase 6: Compatibility & Documentation [checkpoint: 067d1cd]

### Task 6.1: Verify V1 compatibility (AC-012)
- [x] Run full test suite to ensure no regressions (301 tests pass)
- [x] Test all existing V1 tools manually (list_projects, list_tasks, get_task)
- [x] Document behavioral changes (no breaking changes, V2 features are additive)

### Task 6.2: Update documentation
- [x] Update README with V2 features and configuration
- [x] Document which features require V2 credentials
- [x] Add migration guide from cronjob-ticktick

### Task 6.3: Conductor - User Manual Verification 'Phase 6' (Protocol in workflow.md)
- [x] Automated tests passed (301/301, 85% coverage)
- [x] V1 compatibility verified (all existing tools work)
- [x] Documentation complete (README updated with V2 features)

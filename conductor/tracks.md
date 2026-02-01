# Project Tracks

This file tracks all major tracks for the project. Each track has its own detailed plan in its respective folder.

---

## [x] Track: MCP Tools Enhancement ✓
*Link: [./tracks/mcp-tools-enhancement_20260131/](./tracks/mcp-tools-enhancement_20260131/)*

**Status:** Complete
- Phase 1: Open API Features - COMPLETE (9 ACs implemented)
- Phase 2: Developer Experience - COMPLETE (5 ACs implemented)
- Phase 3: V2 API Investigation - COMPLETE (investigated, NOT FEASIBLE due to security)
- Documentation: COMPLETE

---

## [x] Track: Async Performance ✓
*Link: [./tracks/async-performance_20260131/](./tracks/async-performance_20260131/)*

**Status:** Complete
- Async HTTP mit httpx statt sync requests
- Client Singleton-Pattern für bessere Performance
- Code-Refactoring in separate Module (client.py, utils.py, models.py)
- All 10 ACs implemented, 117 tests, 88% coverage

---

## [x] Track: GTD Tools ✓
*Link: [./tracks/gtd-tools_20260131/](./tracks/gtd-tools_20260131/)*

**Status:** Complete
- `gtd_get_engaged_tasks()` - Urgent tasks (high priority / due today / overdue)
- `gtd_get_next_tasks()` - Next tasks (medium priority / due tomorrow)
- `gtd_get_weekly_review()` - Weekly review grouped by urgency
- `gtd_get_someday_tasks()` - Tasks without dates
- All 8 ACs implemented, 234 tests, 88% coverage

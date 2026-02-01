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

## [x] Track: Advanced Filtering ✓
*Link: [./tracks/advanced-filtering_20260131/](./tracks/advanced-filtering_20260131/)*

**Status:** Complete
- Filter nach Priorität (high, medium, low, none)
- Filter nach Datum (today, tomorrow, this_week, overdue, upcoming)
- Filter nach Status (active, completed, all)
- Kombinierbare Filter-Parameter
- All 8 ACs implemented, 172 tests, 88% coverage

---

## [ ] Track: GTD Tools
*Link: [./tracks/gtd-tools_20260131/](./tracks/gtd-tools_20260131/)*

**Status:** New
- `get_engaged_tasks()` - Dringende Tasks (high priority / due today / overdue)
- `get_next_tasks()` - Nächste Tasks (medium priority / due tomorrow)
- `get_weekly_review()` - Übersicht für Weekly Review
- `get_someday_tasks()` - Tasks ohne Datum

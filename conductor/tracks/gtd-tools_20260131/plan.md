# Plan: GTD Tools

## Phase 1: GTD-Modul und Basis-Tools [checkpoint: 982e7a6]

### Task 1.1: GTD-Modul erstellen (AC-006) ✓
- [x] Write failing tests für GTD-Klassifizierung (37 tests)
- [x] Neues Modul `src/ticktick_mcp_py/gtd.py` erstellen
- [x] `is_engaged(task)` Hilfsfunktion (high priority OR due today/overdue)
- [x] `is_next(task)` Hilfsfunktion (medium priority OR due tomorrow)
- [x] `is_someday(task)` Hilfsfunktion (no start_date AND no due_date)
- [x] `classify_for_weekly_review(tasks)` Gruppierungsfunktion
- [x] Tests verifizieren und Coverage >80% (88% achieved)

### Task 1.2: Engaged und Next Tools (AC-001, AC-002) ✓
- [x] Write failing tests für get_engaged_tasks (6 tests)
- [x] Write failing tests für get_next_tasks (5 tests)
- [x] `gtd_get_engaged_tasks()` MCP-Tool implementieren
- [x] `gtd_get_next_tasks()` MCP-Tool implementieren
- [x] Formatierte Ausgabe mit Priorität und Datum
- [x] Tests verifizieren (220 total, 88% coverage)

### Task 1.3: Conductor - User Manual Verification 'Phase 1' (Protocol in workflow.md) ✓
- [x] Automated tests passed (220/220)
- [x] Coverage >80% (88% total, gtd.py 88%)
- [x] User confirmed: "yes"

---

## Phase 2: Weekly Review und Someday [checkpoint: 231e448]

### Task 2.1: Weekly Review Tool (AC-003, AC-005) ✓
- [x] Write failing tests für get_weekly_review (7 tests)
- [x] `gtd_get_weekly_review()` MCP-Tool implementieren
- [x] Gruppierte Ausgabe: Overdue → Today → This Week → No Date
- [x] Zusammenfassung mit Anzahl pro Gruppe
- [x] Tests verifizieren

### Task 2.2: Someday Tool (AC-004) ✓
- [x] Write failing tests für get_someday_tasks (7 tests)
- [x] `gtd_get_someday_tasks()` MCP-Tool implementieren
- [x] Formatierte Ausgabe nach Projekt gruppiert
- [x] Tests verifizieren und Coverage >80% (88% achieved)

### Task 2.3: Conductor - User Manual Verification 'Phase 2' (Protocol in workflow.md) ✓
- [x] Automated tests passed (234/234)
- [x] Coverage >80% (88%)
- [x] User confirmed: "yes"

---

## Phase 3: Dokumentation [checkpoint: c8e7939]

### Task 3.1: README und Docstrings aktualisieren (AC-007, AC-008) ✓
- [x] Docstrings für alle GTD-Tools (in server.py)
- [x] README.md mit GTD-Workflow-Sektion erweitern
- [x] Beispiel: Täglicher GTD-Workflow mit den Tools
- [x] Coverage-Report generieren (88% >80%)

### Task 3.2: Conductor - User Manual Verification 'Phase 3' (Protocol in workflow.md) ✓
- [x] Automated tests passed (234/234)
- [x] Coverage >80% (88%)
- [x] User confirmed: "yes"

---

## Track Complete ✓

All 8 Acceptance Criteria implemented and verified.

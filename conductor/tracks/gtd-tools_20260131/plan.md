# Plan: GTD Tools

## Phase 1: GTD-Modul und Basis-Tools

### Task 1.1: GTD-Modul erstellen (AC-006)
- [ ] Write failing tests für GTD-Klassifizierung
- [ ] Neues Modul `src/ticktick_mcp_py/gtd.py` erstellen
- [ ] `is_engaged(task)` Hilfsfunktion (high priority OR due today/overdue)
- [ ] `is_next(task)` Hilfsfunktion (medium priority OR due tomorrow)
- [ ] `is_someday(task)` Hilfsfunktion (no start_date AND no due_date)
- [ ] `classify_for_weekly_review(tasks)` Gruppierungsfunktion
- [ ] Tests verifizieren und Coverage >80%

### Task 1.2: Engaged und Next Tools (AC-001, AC-002)
- [ ] Write failing tests für get_engaged_tasks
- [ ] Write failing tests für get_next_tasks
- [ ] `get_engaged_tasks()` MCP-Tool implementieren
- [ ] `get_next_tasks()` MCP-Tool implementieren
- [ ] Formatierte Ausgabe mit Priorität und Datum
- [ ] Tests verifizieren

### Task 1.3: Conductor - User Manual Verification 'Phase 1' (Protocol in workflow.md)

---

## Phase 2: Weekly Review und Someday

### Task 2.1: Weekly Review Tool (AC-003, AC-005)
- [ ] Write failing tests für get_weekly_review
- [ ] `get_weekly_review()` MCP-Tool implementieren
- [ ] Gruppierte Ausgabe: Overdue → Today → This Week → No Date
- [ ] Zusammenfassung mit Anzahl pro Gruppe
- [ ] Tests verifizieren

### Task 2.2: Someday Tool (AC-004)
- [ ] Write failing tests für get_someday_tasks
- [ ] `get_someday_tasks()` MCP-Tool implementieren
- [ ] Formatierte Ausgabe nach Projekt gruppiert
- [ ] Tests verifizieren und Coverage >80%

### Task 2.3: Conductor - User Manual Verification 'Phase 2' (Protocol in workflow.md)

---

## Phase 3: Dokumentation

### Task 3.1: README und Docstrings aktualisieren (AC-007, AC-008)
- [ ] Docstrings für alle GTD-Tools
- [ ] README.md mit GTD-Workflow-Sektion erweitern
- [ ] Beispiel: Täglicher GTD-Workflow mit den Tools
- [ ] Coverage-Report generieren (>80%)

### Task 3.2: Conductor - User Manual Verification 'Phase 3' (Protocol in workflow.md)

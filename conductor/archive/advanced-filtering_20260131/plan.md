# Plan: Advanced Filtering

## Phase 1: Filter-Infrastruktur [checkpoint: 4738b5f]

### Task 1.1: Filter-Modul erstellen (AC-006) ✓
- [x] Write failing tests für Filter-Funktionen
- [x] Neues Modul `src/ticktick_mcp_py/filters.py` erstellen
- [x] `filter_by_priority(tasks, priority)` implementieren
- [x] `filter_by_due_date(tasks, due)` implementieren
- [x] `filter_by_status(tasks, status)` implementieren
- [x] `apply_filters(tasks, **filters)` Kombinator implementieren
- [x] Tests verifizieren und Coverage >80% (89% achieved)

### Task 1.2: Conductor - User Manual Verification 'Phase 1' (Protocol in workflow.md) ✓
- [x] Automated tests passed (153/153)
- [x] Coverage >80% (88% total, filters.py 89%)
- [x] User confirmed: "yes"

---

## Phase 2: list_tasks erweitern [checkpoint: 5b95bd6]

### Task 2.1: Parameter zu list_tasks hinzufügen (AC-001, AC-002, AC-003, AC-004, AC-005) ✓
- [x] Write failing tests für neue Parameter (19 tests)
- [x] `priority` Parameter hinzufügen (Optional[str])
- [x] `due` Parameter hinzufügen (Optional[str])
- [x] `status` Parameter hinzufügen (Optional[str], default="active")
- [x] Filter-Logik in list_tasks integrieren
- [x] Abwärtskompatibilität verifizieren
- [x] Tests verifizieren und Coverage >80% (88% achieved)

### Task 2.2: Conductor - User Manual Verification 'Phase 2' (Protocol in workflow.md) ✓
- [x] Automated tests passed (172/172)
- [x] Coverage >80% (88%)
- [x] User confirmed: "yes"

---

## Phase 3: Dokumentation [checkpoint: 4361837]

### Task 3.1: README und Docstrings aktualisieren (AC-007, AC-008) ✓ [fb1391a]
- [x] Docstring von list_tasks aktualisieren
- [x] README.md mit Filter-Beispielen erweitern
- [x] Coverage-Report generieren (88% >80%)

### Task 3.2: Conductor - User Manual Verification 'Phase 3' (Protocol in workflow.md) ✓
- [x] Automated tests passed (172/172)
- [x] Coverage >80% (88%)
- [x] User confirmed: "yes"

# Spec: Advanced Filtering

## Problem

Das aktuelle `list_tasks` Tool unterstützt nur Filterung nach Projekt. Benutzer müssen alle Tasks laden und manuell filtern, um z.B. nur überfällige oder hochpriorisierte Tasks zu sehen. Andere TickTick MCP-Implementierungen (z.B. jen6/ticktick-mcp) bieten erweiterte Filteroptionen.

## Requirements

- Erweiterte Filter-Parameter für `list_tasks` Tool
- Filter nach Priorität, Datum, und Status
- Filter kombinierbar (z.B. high priority + due today)
- Abwärtskompatibel - bestehende Aufrufe funktionieren weiterhin

## Acceptance Criteria

- [ ] **AC-001**: `list_tasks` akzeptiert `priority` Parameter (high, medium, low, none)
- [ ] **AC-002**: `list_tasks` akzeptiert `due` Parameter (today, tomorrow, this_week, overdue, upcoming)
- [ ] **AC-003**: `list_tasks` akzeptiert `status` Parameter (active, completed, all)
- [ ] **AC-004**: Filter sind kombinierbar (z.B. `priority="high", due="today"`)
- [ ] **AC-005**: Ohne Filter-Parameter verhält sich `list_tasks` wie bisher (alle aktiven Tasks)
- [ ] **AC-006**: Filter-Logik ist in separatem Modul `filters.py` implementiert
- [ ] **AC-007**: Alle Filter haben Unit-Tests mit >80% Coverage
- [ ] **AC-008**: Dokumentation in README aktualisiert

## Out of Scope

- Filter nach Tags (V2 API required)
- Volltext-Suche in Task-Inhalt
- Speichern von Filter-Presets
- Neue separate Filter-Tools

## Status

- **Created**: 2026-01-31
- **Approved**: 2026-01-31
- **Implemented**: pending
- **Verified**: pending

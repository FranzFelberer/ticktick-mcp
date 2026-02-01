# Spec: GTD Tools

## Problem

Produktivitäts-Enthusiasten nutzen oft die "Getting Things Done" (GTD) Methodik von David Allen. Das aktuelle MCP-Server bietet keine speziellen Tools für GTD-Workflows. Benutzer müssen Tasks manuell filtern, um ihre "Engaged" (jetzt zu tun) oder "Next" (als nächstes) Listen zu erstellen. Andere Implementierungen wie jacepark12/ticktick-mcp bieten dedizierte GTD-Tools.

## Requirements

- Dedizierte Tools für GTD-Workflows
- Engaged: Dringende Tasks die sofort Aufmerksamkeit brauchen
- Next: Tasks für die nächste Arbeitssession
- Weekly Review: Übersicht für wöchentliche Planung
- Someday: Tasks ohne Zeitdruck für "irgendwann"

## Acceptance Criteria

- [x] **AC-001**: Neues Tool `gtd_get_engaged_tasks()` - High priority ODER (due today ODER overdue)
- [x] **AC-002**: Neues Tool `gtd_get_next_tasks()` - Medium priority ODER due tomorrow
- [x] **AC-003**: Neues Tool `gtd_get_weekly_review()` - Alle Tasks gruppiert nach: Overdue, Today, This Week, No Date
- [x] **AC-004**: Neues Tool `gtd_get_someday_tasks()` - Tasks ohne Start- und Due-Date
- [x] **AC-005**: Alle GTD-Tools haben aussagekräftige, formatierte Ausgabe
- [x] **AC-006**: GTD-Logik ist in separatem Modul `gtd.py` implementiert
- [x] **AC-007**: Alle Tools haben Unit-Tests mit >80% Coverage (88% overall)
- [x] **AC-008**: Dokumentation in README mit GTD-Workflow-Beispielen

## Out of Scope

- Kontexte (@home, @work, etc.) - würde Tags benötigen (V2 API)
- Projekte im GTD-Sinne (hierarchische Ziele)
- Automatische Task-Priorisierung
- Integration mit Kalender

## Status

- **Created**: 2026-01-31
- **Approved**: 2026-01-31
- **Implemented**: 2026-02-01
- **Verified**: 2026-02-01

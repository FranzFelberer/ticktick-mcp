# Spec: V2 API Support

## Problem

Die TickTick Open API (V1) hat Limitierungen: keine erledigten Tasks, kein Inbox-Zugriff, keine Tags, keine Suche. Diese Features sind nur über die interne V2 API verfügbar, die Username/Password-Authentifizierung erfordert. Für persönliche Nutzung ist das akzeptabel.

Zusätzlich existiert ein separates Projekt (cronjob-ticktick) das erledigte Tasks alphabetisch sortiert. Diese Funktionalität soll in den MCP Server integriert werden.

## Requirements

- V2-Authentifizierung via `TICKTICK_USERNAME` und `TICKTICK_PASSWORD` in `.env`
- Integration in bestehenden `AsyncTickTickClient` (kein separater Client)
- Graceful degradation: V2-Features geben leere Ergebnisse mit Hinweis zurück wenn Credentials fehlen
- Session-Management für V2 API (Login, Token-Cookie)
- Sortier-Funktionalität aus cronjob-ticktick übernehmen

## Acceptance Criteria

### Authentifizierung
- [ ] **AC-001**: V2-Credentials können via `TICKTICK_USERNAME` und `TICKTICK_PASSWORD` in `.env` konfiguriert werden
- [ ] **AC-002**: `AsyncTickTickClient` führt V2-Login durch und cached die Session (Cookie-basiert)
- [ ] **AC-003**: Bei fehlenden V2-Credentials geben V2-Features leere Ergebnisse mit Hinweis zurück (kein Fehler)

### Completed Tasks
- [ ] **AC-004**: `list_tasks(status="completed")` gibt erledigte Tasks zurück (V2 API)
- [ ] **AC-005**: `update_completed_task()` kann erledigte Tasks aktualisieren (completedTime, title, etc.)
- [ ] **AC-006**: `sort_completed_tasks(project_name)` sortiert erledigte Tasks eines Projekts alphabetisch (via completedTime-Manipulation)

### Inbox Support
- [ ] **AC-007**: `list_tasks(project_name="Inbox")` funktioniert - Inbox-ID wird via V2 Batch-Endpoint ermittelt

### Tags
- [ ] **AC-008**: `list_tags()` gibt alle Tags zurück (V2 API)
- [ ] **AC-009**: `add_tag(task_title, tag_name)` fügt einen Tag zu einem Task hinzu
- [ ] **AC-010**: `remove_tag(task_title, tag_name)` entfernt einen Tag von einem Task

### Search
- [ ] **AC-011**: `search_tasks(query)` durchsucht Tasks nach Titel/Content (V2 API)

### Kompatibilität
- [ ] **AC-012**: Bestehende V1-Features funktionieren weiterhin unverändert (keine Breaking Changes)

## Out of Scope

- Multi-User Support / öffentliche Veröffentlichung mit V2
- V2-Session Refresh (bei Ablauf: neu einloggen)
- Andere V2-Features (Habits, Pomodoro, etc.)
- Automatische Cron-Scheduling (externer Cron ruft MCP-Tool auf)

## Status

- **Created**: 2026-02-01
- **Approved**: 2026-02-01
- **Implemented**: pending
- **Verified**: pending

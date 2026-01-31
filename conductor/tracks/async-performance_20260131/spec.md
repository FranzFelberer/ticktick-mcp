# Spec: Async Performance

## Problem

Der aktuelle Code verwendet synchrone HTTP-Calls (`requests`) innerhalb von async-Funktionen, was den Event-Loop blockiert und die Performance bei mehreren gleichzeitigen Anfragen verschlechtert. Zusätzlich wird der TickTick-Client bei jedem Tool-Aufruf neu erstellt, was unnötigen Overhead verursacht. Die gesamte Logik befindet sich in einer einzigen Datei (`server.py` mit ~970 Zeilen), was die Wartbarkeit erschwert.

## Requirements

- HTTP-Client von `requests` (sync) auf `httpx` (async) umstellen
- Client-Instanz cachen (Singleton-Pattern) statt bei jedem Aufruf neu zu erstellen
- Code in logische Module aufteilen für bessere Wartbarkeit
- Bestehende Funktionalität und Tests müssen weiterhin funktionieren
- Code-Coverage >80% beibehalten

## Acceptance Criteria

- [x] **AC-001**: Alle HTTP-Calls verwenden `httpx.AsyncClient` statt `requests`
- [x] **AC-002**: `TickTickClient` ist ein Singleton - wird einmal erstellt und wiederverwendet
- [x] **AC-003**: Neues Modul `client.py` enthält die `AsyncTickTickClient`-Klasse
- [x] **AC-004**: Neues Modul `utils.py` enthält Hilfsfunktionen (date formatting, Levenshtein, error formatting)
- [x] **AC-005**: Neues Modul `models.py` enthält Pydantic-Models für Task, Project, etc.
- [x] **AC-006**: `server.py` enthält nur noch MCP-Tool-Definitionen und verwendet die anderen Module
- [x] **AC-007**: Alle bestehenden Tests passen weiterhin (ggf. mit Anpassungen für async)
- [x] **AC-008**: Code-Coverage bleibt >80% (88% achieved)
- [x] **AC-009**: `httpx` ist in `pyproject.toml` als Dependency hinzugefügt
- [x] **AC-010**: `tech-stack.md` ist aktualisiert (httpx statt requests, neue Modulstruktur)

## Out of Scope

- Neue Features (Filtering, Batch-Operations, etc.)
- V2 API Integration
- Token-Refresh-Logik (separater Track)
- Performance-Benchmarking

## Status

- **Created**: 2026-01-31
- **Approved**: 2026-01-31
- **Implemented**: 2026-01-31
- **Verified**: 2026-01-31

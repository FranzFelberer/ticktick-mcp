# Plan: Async Performance

## Phase 1: Vorbereitung und Infrastruktur [checkpoint: 896a964]

### Task 1.1: Dependencies und Tech-Stack aktualisieren (AC-009, AC-010) [6bcfdc2]
- [x] `httpx` zu `pyproject.toml` hinzufügen
- [x] `pydantic` zu `pyproject.toml` hinzufügen (falls nicht vorhanden)
- [x] `tech-stack.md` aktualisieren (httpx, neue Modulstruktur)
- [x] Dependencies installieren und verifizieren

### Task 1.2: Conductor - User Manual Verification 'Phase 1' (Protocol in workflow.md) [896a964]
- [x] Automated tests passed (65/65)
- [x] Manual verification completed
- [x] User confirmed: "yes"

---

## Phase 2: Module extrahieren (Utils & Models)

### Task 2.1: Utils-Modul erstellen (AC-004) ✓
- [x] Write failing tests für utils-Funktionen
- [x] Neues Modul `src/ticktick_mcp_py/utils.py` erstellen
- [x] `format_date`, `format_date_for_api` extrahieren
- [x] `format_api_error` extrahieren
- [x] `levenshtein_distance`, `find_task_by_title` extrahieren
- [~] `call_with_retry` extrahieren (später async anpassen) - deferred to Phase 3
- [x] Tests verifizieren und Coverage >80% (94% achieved)

### Task 2.2: Models-Modul erstellen (AC-005) ✓
- [x] Write failing tests für Pydantic-Models
- [x] Neues Modul `src/ticktick_mcp_py/models.py` erstellen
- [x] `TaskModel` mit allen Feldern definieren
- [x] `ProjectModel` definieren
- [x] `SubtaskModel` definieren
- [x] Tests verifizieren und Coverage >80% (100% achieved)

### Task 2.3: Conductor - User Manual Verification 'Phase 2' (Protocol in workflow.md) ✓
- [x] Automated tests passed (104/104)
- [x] Coverage >80% (83% total, utils 94%, models 100%)
- [x] User confirmed: "yes"

---

## Phase 3: Async Client implementieren

### Task 3.1: AsyncTickTickClient erstellen (AC-001, AC-003) ✓
- [x] Write failing tests für async client methods
- [x] Neues Modul `src/ticktick_mcp_py/client.py` erstellen
- [x] `AsyncTickTickClient` Klasse mit `httpx.AsyncClient`
- [x] Async Methoden: `list_projects()`, `list_tasks()`, `get_task()`
- [x] Async Methoden: `create_task()`, `update_task()`
- [x] Async Methoden: `complete_task()`, `delete_task()`
- [x] Tests verifizieren und Coverage >80% (90% achieved)

### Task 3.2: Singleton-Pattern implementieren (AC-002) ✓
- [x] Write failing tests für Singleton-Verhalten
- [x] `get_client()` als async Singleton implementieren
- [x] Client-Instanz cachen (modul-level mit asyncio.Lock)
- [x] Token-Laden nur beim ersten Aufruf
- [x] Tests verifizieren

### Task 3.3: Conductor - User Manual Verification 'Phase 3' (Protocol in workflow.md) ✓
- [x] Automated tests passed (119/119)
- [x] Coverage >80% (client.py 90%)
- [x] User confirmed: "yes"

---

## Phase 4: Server refactoren

### Task 4.1: Server.py auf neue Module umstellen (AC-006) ✓
- [x] Imports von `utils`, `models`, `client` hinzufügen
- [x] Alte Inline-Funktionen durch Imports ersetzen
- [x] `get_client()` auf async Singleton umstellen
- [x] Alle Tool-Funktionen auf async client umstellen
- [x] Alte `TickTickOpenAPIClient` Klasse entfernen
- [x] Alte Hilfsfunktionen entfernen
- [x] Server.py reduced from 974 to 685 lines

### Task 4.2: Tests anpassen und verifizieren (AC-007, AC-008) ✓
- [x] Test-Imports aktualisieren
- [x] Mocks für async client anpassen (AsyncMock)
- [x] Alle Tests ausführen und Fehler beheben (117 passed)
- [x] Coverage-Report generieren (88% total)

### Task 4.3: Conductor - User Manual Verification 'Phase 4' (Protocol in workflow.md) ✓
- [x] Automated tests passed (117/117)
- [x] Coverage >80% (88% total)
- [x] User confirmed: "yes"

---

## Track Complete ✓

All Acceptance Criteria implemented and verified.

# V2 API Investigation Report

**Task 3.1: Investigate V2 API authentication (AC-015)**
**Date:** 2026-01-31

---

## Executive Summary

The TickTick V2 API is an **undocumented internal API** used by the TickTick web application. It provides access to features not available in the official Open API v1, including Inbox access, tags, completed tasks, and search functionality.

**Key Finding:** The V2 API uses **username/password session-based authentication**, which is fundamentally incompatible with our current OAuth2-based implementation.

---

## 1. Authentication Methods

### V1 (Open API) - Currently Used
- **Protocol:** OAuth2 Authorization Code Flow
- **Token Type:** Bearer token
- **Scopes:** `tasks:read`, `tasks:write`
- **Credentials:** Client ID + Client Secret (app credentials)
- **User Action:** One-time browser authorization
- **Token Lifetime:** ~6 months (15,551,999 seconds)

### V2 (Internal API)
- **Protocol:** Session-based authentication
- **Login Endpoint:** `POST https://api.ticktick.com/api/v2/user/signin`
- **Parameters:** `wc=true&remember=true`
- **Credentials:** User's email + password (personal credentials)
- **Token Storage:** Session cookie (`t`) + access token in response
- **Token Lifetime:** Unknown (session-based)

### Authentication Incompatibility

| Aspect | V1 (OAuth2) | V2 (Session) |
|--------|-------------|--------------|
| Credential type | App credentials | User credentials |
| User involvement | One-time consent | Direct password |
| Security model | Delegated access | Full account access |
| Revocation | User can revoke in TickTick settings | User must change password |
| Token reuse | Long-lived, cacheable | Session-dependent |

**The V2 API requires storing the user's actual password**, which is a significant security concern and fundamentally different from OAuth2.

---

## 2. V2 API Endpoints

### Batch/Sync Endpoint (Primary)
```
GET https://api.ticktick.com/api/v2/batch/check/0
```
Returns comprehensive account data:
- `inboxId` - The user's Inbox project ID
- `projectGroups` - Project folders
- `projectProfiles` - All projects including Inbox
- `syncTaskBean.update` - Uncompleted tasks
- `tags` - All user tags

### Completed Tasks
```
GET https://api.ticktick.com/api/v2/project/all/completedInAll/
```
Parameters:
- `from` - Start date (optional)
- `to` - End date (optional)
- `limit` - Max results (optional)

### Tag Operations
```
POST   /api/v2/batch/tag     - Create/update tags
PUT    /api/v2/tag/rename    - Rename tag
PUT    /api/v2/tag/merge     - Merge tags
DELETE /api/v2/tag           - Delete tag (param: name=)
```

### Task Operations
```
POST   /api/v2/batch/task    - Batch add/update tasks
DELETE /api/v2/task          - Delete individual task
```

---

## 3. Feature Availability

| Feature | V1 (Open API) | V2 (Internal API) |
|---------|--------------|-------------------|
| List projects | ✓ | ✓ |
| CRUD tasks | ✓ | ✓ |
| Inbox access | ✗ | ✓ |
| Tags | ✗ | ✓ |
| Completed tasks | ✗ | ✓ |
| Search | ✗ | ✓ (via batch) |
| Reminders | ✓ | ✓ |
| Subtasks | ✓ | ✓ |

---

## 4. Stability and Risk Assessment

### Risk: HIGH

| Risk Factor | Assessment | Impact |
|-------------|------------|--------|
| **API Stability** | Undocumented, may change without notice | Could break at any time |
| **ToS Compliance** | May violate Terms of Service | Account suspension risk |
| **Security** | Requires storing user passwords | Security liability |
| **Maintenance** | Community-maintained knowledge | Limited support |
| **Authentication** | Different auth model | Requires dual-auth or migration |

### Mitigations (if implemented)
1. Abstract V2 calls behind interface for easy replacement
2. Clear user warnings about undocumented API usage
3. Graceful degradation when V2 endpoints fail
4. Optional opt-in (not default behavior)

---

## 5. Implementation Options

### Option A: Separate V2 Client (Hybrid Approach)
Add optional V2 client alongside existing V1 client:
- User provides username/password separately
- V2 features enabled only when V2 credentials configured
- Existing V1 functionality unchanged

**Pros:** Non-breaking, user choice
**Cons:** Two auth systems, complexity

### Option B: Full Migration to V2
Replace V1 with V2 for all operations:
- Single auth method (username/password)
- Access to all features

**Pros:** Simpler architecture, full features
**Cons:** Security concerns, breaking change, ToS risk

### Option C: V1 Only (Current)
Continue with Open API v1 only:
- Document limitations (no Inbox, tags, completed tasks)
- Wait for official API expansion

**Pros:** Stable, supported, secure
**Cons:** Missing features

---

## 6. Recommendations

### Primary Recommendation: Option C (Stay V1 Only)

**Rationale:**
1. **Security:** Storing user passwords is a significant liability
2. **Stability:** Undocumented APIs break without warning
3. **ToS Compliance:** Using internal APIs may violate terms
4. **Architecture:** Current OAuth2 implementation is clean and standard

### Documented Limitations
The following features are NOT available via the official Open API v1:
- Access to Inbox (use "Privat" or other named projects)
- Tag management
- Listing completed tasks
- Search across all tasks

### Alternative Approaches
1. **Feature request:** Submit request to TickTick for Open API expansion
2. **Workarounds:**
   - Use named projects instead of Inbox
   - Store tags in task content/description
   - Track completion status client-side

---

## 7. Existing Libraries Reference

| Library | API Version | Auth Method |
|---------|-------------|-------------|
| [ticktick-py](https://github.com/lazeroffmichael/ticktick-py) | V2 | Username/Password |
| [pyticktick](https://pyticktick.pretzer.io/) | V1 + V2 | OAuth2 / Session |
| [ticktick-mcp-v2](https://github.com/yidianyiko/ticktick-mcp-v2) | V2 | Username/Password |
| **This project** | V1 | OAuth2 |

---

## Conclusion

While the V2 API offers valuable features (Inbox, tags, completed tasks), the security and stability risks outweigh the benefits for this MCP server implementation.

**Recommendation:** Continue with V1 (Open API) and document limitations. If specific V2 features are critical, implement them as optional with explicit user consent and security warnings.

---

## Appendix A: Detailed V2 API Endpoint Documentation (AC-016)

### A.1 Batch Check Endpoint (Inbox ID Retrieval)

```
GET https://api.ticktick.com/api/v2/batch/check/0
```

**Response Structure:**
```json
{
  "inboxId": "abc123...",
  "projectProfiles": [
    {"id": "...", "name": "Project Name", "kind": "TASK", ...}
  ],
  "projectGroups": [...],
  "syncTaskBean": {
    "update": [/* uncompleted tasks */]
  },
  "tags": [
    {"name": "tag-name", "sortOrder": 0, "sortType": "project", "color": "#..."}
  ]
}
```

**Key Fields:**
- `inboxId`: The special Inbox project ID (not exposed in Open API)
- `projectProfiles`: All projects including system projects
- `tags`: Complete list of user tags

---

### A.2 Tags Endpoints

**Create/Update Tags:**
```
POST https://api.ticktick.com/api/v2/batch/tag
Content-Type: application/json

{"add": [{"name": "new-tag", "color": "#ff0000"}]}
{"update": [{"name": "existing-tag", "color": "#00ff00"}]}
```

**Rename Tag:**
```
PUT https://api.ticktick.com/api/v2/tag/rename
Content-Type: application/json

{"name": "old-name", "newName": "new-name"}
```

**Merge Tags:**
```
PUT https://api.ticktick.com/api/v2/tag/merge
Content-Type: application/json

{"name": "source-tag", "newName": "target-tag"}
```

**Delete Tag:**
```
DELETE https://api.ticktick.com/api/v2/tag?name=tag-name
```

---

### A.3 Search Endpoint

Search is performed via the batch check endpoint. Tasks are filtered client-side from the `syncTaskBean.update` array. There is no dedicated server-side search endpoint documented.

**Alternative:** Use batch endpoint and filter locally by:
- Title contains query
- Content contains query
- Tag matches

---

### A.4 Completed Tasks Endpoint

```
GET https://api.ticktick.com/api/v2/project/all/completedInAll/
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `from` | ISO date | Start date filter |
| `to` | ISO date | End date filter |
| `limit` | integer | Max results to return |

**Example:**
```
GET /api/v2/project/all/completedInAll/?from=2026-01-01&to=2026-01-31&limit=100
```

**Response:** Array of completed task objects.

---

### A.5 Move Task Endpoint

```
POST https://api.ticktick.com/api/v2/batch/task
Content-Type: application/json

{
  "update": [{
    "id": "task-id",
    "projectId": "new-project-id"
  }]
}
```

Moving a task is done via the batch task update by changing the `projectId` field.

---

## Appendix B: V2 API Authentication Code Example

```python
# For reference only - NOT RECOMMENDED for implementation
import requests

V2_BASE_URL = "https://api.ticktick.com/api/v2"

def v2_login(username: str, password: str) -> dict:
    """Login to V2 API (requires user password)."""
    session = requests.Session()
    response = session.post(
        f"{V2_BASE_URL}/user/signin",
        json={"username": username, "password": password},
        params={"wc": "true", "remember": "true"},
        headers={"User-Agent": "Mozilla/5.0"}
    )
    response.raise_for_status()
    data = response.json()
    # Token is in response and cookies['t']
    return {
        "token": data.get("token"),
        "cookies": session.cookies
    }

def v2_batch_check(token: str, cookies) -> dict:
    """Get inbox ID, projects, tasks, tags."""
    response = requests.get(
        f"{V2_BASE_URL}/batch/check/0",
        cookies=cookies,
        headers={
            "Authorization": f"Bearer {token}",
            "User-Agent": "Mozilla/5.0"
        }
    )
    response.raise_for_status()
    return response.json()
    # response["inboxId"] contains Inbox project ID
```

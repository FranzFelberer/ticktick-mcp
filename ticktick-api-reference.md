# TickTick Open API Reference

> Source: https://developer.ticktick.com/api#/openapi

## Introduction

TickTick is a powerful task management application that allows users to easily manage and organize their daily tasks, deadlines, and projects. With TickTick Open API, developers can integrate TickTick's powerful task management features into their own applications and create a seamless user experience.

## Getting Started

To get started using the TickTick Open API, you will need to register your application and obtain a client ID and client secret. You can register your application by visiting the [TickTick Developer Center](https://developer.ticktick.com/manage). Once registered, you will receive a client ID and client secret which you will use to authenticate your requests.

---

## Authorization

### Get Access Token

In order to call TickTick's Open API, it is necessary to obtain an access token for the corresponding user. TickTick uses the OAuth2 protocol to obtain the access token.

### First Step

Redirect the user to the TickTick authorization page: `https://ticktick.com/oauth/authorize`

**Required Parameters:**

| Name | Description |
|------|-------------|
| `client_id` | Application unique id |
| `scope` | Spaces-separated permission scope. Available scopes: `tasks:write` `tasks:read` |
| `state` | Passed to redirect url as is |
| `redirect_uri` | User-configured redirect url |
| `response_type` | Fixed as `code` |

**Example:**
```
https://ticktick.com/oauth/authorize?scope=scope&client_id=client_id&state=state&redirect_uri=redirect_uri&response_type=code
```

### Second Step

After the user grants access, TickTick will redirect the user back to your application's `redirect_uri` with an authorization code as a query parameter.

| Name | Description |
|------|-------------|
| `code` | Authorization code for subsequent access tokens |
| `state` | state parameter passed in the first step |

### Third Step

To exchange the authorization code for an access token, make a POST request to `https://ticktick.com/oauth/token` with the following parameters (Content-Type: application/x-www-form-urlencoded):

| Name | Description |
|------|-------------|
| `client_id` | The username is located in the **HEADER** using the **Basic Auth** authentication method |
| `client_secret` | The password is located in the **HEADER** using the **Basic Auth** authentication method |
| `code` | The code obtained in the second step |
| `grant_type` | grant type, now only `authorization_code` |
| `scope` | spaces-separated permission scope. Available scopes: `tasks:write` `tasks:read` |
| `redirect_uri` | user-configured redirect url |

**Response:**
```json
{
  "access_token": "access token value"
}
```

### Request OpenAPI

Set `Authorization` in the header, the value is `Bearer <access_token_value>`

```
Authorization: Bearer e*****b
```

---

## API Reference

The TickTick Open API provides a RESTful interface for accessing and managing user tasks, lists, and other related resources. The API is based on the standard HTTP protocol and supports JSON data formats.

**Base URL:** `api.ticktick.com`

---

## Task

### Get Task By Project ID And Task ID

```
GET /open/v1/project/{projectId}/task/{taskId}
```

**Parameters:**

| Type | Name | Description | Schema |
|------|------|-------------|--------|
| Path | `projectId` *required* | Project identifier | string |
| Path | `taskId` *required* | Task identifier | string |

**Responses:**

| HTTP Code | Description | Schema |
|-----------|-------------|--------|
| 200 | OK | Task |
| 401 | Unauthorized | No Content |
| 403 | Forbidden | No Content |
| 404 | Not Found | No Content |

**Example Request:**
```http
GET /open/v1/project/{{projectId}}/task/{{taskId}} HTTP/1.1
Host: api.ticktick.com
Authorization: Bearer {{token}}
```

**Example Response:**
```json
{
  "id": "63b7bebb91c0a5474805fcd4",
  "isAllDay": true,
  "projectId": "6226ff9877acee87727f6bca",
  "title": "Task Title",
  "content": "Task Content",
  "desc": "Task Description",
  "timeZone": "America/Los_Angeles",
  "repeatFlag": "RRULE:FREQ=DAILY;INTERVAL=1",
  "startDate": "2019-11-13T03:00:00+0000",
  "dueDate": "2019-11-14T03:00:00+0000",
  "reminders": ["TRIGGER:P0DT9H0M0S", "TRIGGER:PT0S"],
  "priority": 1,
  "status": 0,
  "completedTime": "2019-11-13T03:00:00+0000",
  "sortOrder": 12345,
  "items": [
    {
      "id": "6435074647fd2e6387145f20",
      "status": 0,
      "title": "Item Title",
      "sortOrder": 12345
    }
  ]
}
```

---

### Create Task

```
POST /open/v1/task
```

**Parameters (Body - JSON):**

| Name | Description | Schema |
|------|-------------|--------|
| `title` *required* | Task title | string |
| `projectId` *required* | Project id | string |
| `content` | Task content | string |
| `desc` | Description of checklist | string |
| `isAllDay` | All day | boolean |
| `startDate` | Start date and time in `yyyy-MM-dd'T'HH:mm:ssZ` format. Example: `2019-11-13T03:00:00+0000` | date |
| `dueDate` | Due date and time in `yyyy-MM-dd'T'HH:mm:ssZ` format. Example: `2019-11-13T03:00:00+0000` | date |
| `timeZone` | The time zone in which the time is specified | string |
| `reminders` | Lists of reminders specific to the task | list |
| `repeatFlag` | Recurring rules of task (RRULE format) | string |
| `priority` | The priority of task, default is "0" | integer |
| `sortOrder` | The order of task | integer |
| `items` | The list of subtasks | list |

**Subtask Item Fields:**

| Name | Description | Schema |
|------|-------------|--------|
| `items.title` | Subtask title | string |
| `items.startDate` | Start date and time in `yyyy-MM-dd'T'HH:mm:ssZ` format | date |
| `items.isAllDay` | All day | boolean |
| `items.sortOrder` | The order of subtask | integer |
| `items.timeZone` | The time zone in which the Start time is specified | string |
| `items.status` | The completion status of subtask | integer |
| `items.completedTime` | Completed time in `yyyy-MM-dd'T'HH:mm:ssZ` format | date |

**Responses:**

| HTTP Code | Description | Schema |
|-----------|-------------|--------|
| 200 | OK | Task |
| 201 | Created | No Content |
| 401 | Unauthorized | No Content |
| 403 | Forbidden | No Content |
| 404 | Not Found | No Content |

**Example Request:**
```http
POST /open/v1/task HTTP/1.1
Host: api.ticktick.com
Authorization: Bearer {{token}}
Content-Type: application/json

{
  "title": "My Task",
  "projectId": "6226ff9877acee87727f6bca",
  "content": "Task details here",
  "startDate": "2019-11-13T03:00:00+0000",
  "dueDate": "2019-11-14T03:00:00+0000",
  "priority": 1
}
```

---

### Update Task

```
POST /open/v1/task/{taskId}
```

**Parameters:**

| Type | Name | Description | Schema |
|------|------|-------------|--------|
| Path | `taskId` *required* | Task identifier | string |

**Body Parameters (JSON):**

| Name | Description | Schema |
|------|-------------|--------|
| `id` *required* | Task id | string |
| `projectId` *required* | Project id | string |
| `title` | Task title | string |
| `content` | Task content | string |
| `desc` | Description of checklist | string |
| `isAllDay` | All day | boolean |
| `startDate` | Start date and time in `yyyy-MM-dd'T'HH:mm:ssZ` format | date |
| `dueDate` | Due date and time in `yyyy-MM-dd'T'HH:mm:ssZ` format | date |
| `timeZone` | The time zone in which the time is specified | string |
| `reminders` | Lists of reminders specific to the task | list |
| `repeatFlag` | Recurring rules of task | string |
| `priority` | The priority of task, default is "normal" | integer |
| `sortOrder` | The order of task | integer |
| `items` | The list of subtasks | list |

**Subtask Item Fields:** Same as Create Task

**Responses:**

| HTTP Code | Description | Schema |
|-----------|-------------|--------|
| 200 | OK | Task |
| 201 | Created | No Content |
| 401 | Unauthorized | No Content |
| 403 | Forbidden | No Content |
| 404 | Not Found | No Content |

**Example Request:**
```http
POST /open/v1/task/{{taskId}} HTTP/1.1
Host: api.ticktick.com
Authorization: Bearer {{token}}
Content-Type: application/json

{
  "id": "63b7bebb91c0a5474805fcd4",
  "projectId": "6226ff9877acee87727f6bca",
  "title": "Updated Task Title",
  "priority": 3
}
```

---

### Complete Task

```
POST /open/v1/project/{projectId}/task/{taskId}/complete
```

**Parameters:**

| Type | Name | Description | Schema |
|------|------|-------------|--------|
| Path | `projectId` *required* | Project identifier | string |
| Path | `taskId` *required* | Task identifier | string |

**Responses:**

| HTTP Code | Description | Schema |
|-----------|-------------|--------|
| 200 | OK | No Content |
| 401 | Unauthorized | No Content |
| 403 | Forbidden | No Content |
| 404 | Not Found | No Content |

**Example Request:**
```http
POST /open/v1/project/{{projectId}}/task/{{taskId}}/complete HTTP/1.1
Host: api.ticktick.com
Authorization: Bearer {{token}}
```

---

### Delete Task

```
DELETE /open/v1/project/{projectId}/task/{taskId}
```

**Parameters:**

| Type | Name | Description | Schema |
|------|------|-------------|--------|
| Path | `projectId` *required* | Project identifier | string |
| Path | `taskId` *required* | Task identifier | string |

**Responses:**

| HTTP Code | Description | Schema |
|-----------|-------------|--------|
| 200 | OK | No Content |
| 201 | Created | No Content |
| 401 | Unauthorized | No Content |
| 403 | Forbidden | No Content |
| 404 | Not Found | No Content |

**Example Request:**
```http
DELETE /open/v1/project/{{projectId}}/task/{{taskId}} HTTP/1.1
Host: api.ticktick.com
Authorization: Bearer {{token}}
```

---

## Project

### Get User Project

```
GET /open/v1/project
```

Returns all projects/lists for the authenticated user.

**Responses:**

| HTTP Code | Description | Schema |
|-----------|-------------|--------|
| 200 | OK | Array of Project |
| 401 | Unauthorized | No Content |

**Example Request:**
```http
GET /open/v1/project HTTP/1.1
Host: api.ticktick.com
Authorization: Bearer {{token}}
```

---

## Habit

> Added from the official Open API documentation (section "Habit"). Notes
> marked *verified* were checked against the live API in December 2026.

### Get All Habits

```
GET /open/v1/habit
```

Returns an array of Habit. *Verified:* archived habits (`status` 1) are not included.

### Get Habit By Habit ID

```
GET /open/v1/habit/{habitId}
```

Returns one Habit, archived ones included.

### Create Habit

```
POST /open/v1/habit
```

Body: Habit fields, `name` required (max. 1000 characters). Example:

```json
{
  "name": "Read",
  "type": "Boolean",
  "goal": 1.0,
  "step": 1.0,
  "unit": "Count",
  "repeatRule": "RRULE:FREQ=DAILY;INTERVAL=1",
  "reminders": ["21:00"]
}
```

### Update Habit

```
POST /open/v1/habit/{habitId}
```

Body: any Habit fields. *Verified:* a partial body (e.g. `{"status": 1}`)
changes only those fields; the others stay.

### Create Or Update Habit Check-In

```
POST /open/v1/habit/{habitId}/checkin
```

| Field | Type | Description |
|-------|------|-------------|
| `stamp` *required* | integer | Day in `YYYYMMDD` format, e.g. `20260407` |
| `time` | string | Check-in time, `yyyy-MM-dd'T'HH:mm:ssZ` |
| `opTime` | string | Operation time, `yyyy-MM-dd'T'HH:mm:ssZ` |
| `value` | number | Check-in value, default `1.0` |
| `goal` | number | Check-in goal, default `1.0` |
| `status` | integer | Check-in status (values not documented) |

Response: `{"habitId": "...", "checkins": [{"stamp": 20260407, "value": 1.0, "goal": 1.0, ...}]}`.
A second check-in for the same `stamp` overwrites the first.
*Verified:* a check-in with `value` equal to `goal` and no `status` (stored as
`status` 0) shows as done in the app.

### Get Habit Check-Ins

```
GET /open/v1/habit/checkins?habitIds={id1},{id2}&from={YYYYMMDD}&to={YYYYMMDD}
```

Returns an array of `{"habitId", "year", "checkins": [...]}`.
*Verified:* `to` is exclusive (`from=20261220&to=20261220` returns nothing,
`to=20261221` returns the check-in of 20 December).

### Habit Object

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Habit identifier |
| `name` | string | Habit name |
| `iconRes` | string | Icon resource, e.g. `habit_reading` |
| `color` | string | Hex color |
| `sortOrder` | integer | Sort order |
| `status` | integer | *Verified:* 0 = active, 1 = archived (other values not documented) |
| `archivedTime` | string | Archive timestamp (stayed `null` after archiving via `status` 1) |
| `encouragement` | string | Motivational text |
| `totalCheckIns` | integer | Number of check-ins |
| `createdTime`, `modifiedTime` | string | Timestamps |
| `type` | string | `Boolean` (done / not done) or `Real` (amount) |
| `goal` | number | Daily goal |
| `step` | number | Amount per quick check-in |
| `unit` | string | Unit, e.g. `Count`, `Minute` |
| `etag` | string | Version tag |
| `repeatRule` | string | RRULE, e.g. `RRULE:FREQ=WEEKLY;INTERVAL=1;BYDAY=MO,WE,FR` |
| `reminders` | array | Reminder times `HH:MM`, no time zone |
| `recordEnable` | boolean | Whether a note can be recorded per check-in |
| `sectionId` | string | Section (morning/afternoon/night group in the app) |
| `targetDays` | integer | Target number of days |
| `targetStartDate` | integer | Start day `YYYYMMDD` |
| `completedCycles` | integer | Completed cycles |
| `exDates` | array | Excluded dates |
| `style` | integer | Display style |

---

## Data Models

### Task Object

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Task unique identifier |
| `projectId` | string | Project/list ID the task belongs to |
| `title` | string | Task title |
| `content` | string | Task content/notes |
| `desc` | string | Task description (checklist description) |
| `isAllDay` | boolean | Whether it's an all-day task |
| `startDate` | string | Start date (ISO 8601 format: `yyyy-MM-dd'T'HH:mm:ssZ`) |
| `dueDate` | string | Due date (ISO 8601 format: `yyyy-MM-dd'T'HH:mm:ssZ`) |
| `timeZone` | string | Timezone (e.g., "America/Los_Angeles") |
| `reminders` | array | Array of reminder triggers (RFC 5545 format, e.g., "TRIGGER:P0DT9H0M0S") |
| `repeatFlag` | string | Recurrence rule (RRULE format, e.g., "RRULE:FREQ=DAILY;INTERVAL=1") |
| `priority` | integer | Priority level (0=none/normal, 1=low, 3=medium, 5=high) |
| `status` | integer | Task status (0=active, 2=completed) |
| `completedTime` | string | Completion timestamp |
| `sortOrder` | integer | Sort order value |
| `items` | array | Array of subtask items |

### Subtask Item Object

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Subtask unique identifier |
| `title` | string | Subtask title |
| `status` | integer | Status (0=incomplete, 1=complete) |
| `sortOrder` | integer | Sort order value |
| `startDate` | string | Start date |
| `isAllDay` | boolean | Whether it's an all-day item |
| `timeZone` | string | Timezone |
| `completedTime` | string | Completion timestamp |

---

## Authentication Notes

- All API requests require Bearer token authentication
- Tokens are obtained through the OAuth2 flow described above
- Include the header: `Authorization: Bearer <your_access_token>`
- Tokens may expire; implement token refresh as needed

## Rate Limits

Refer to the official TickTick developer documentation for current rate limit information.

---

*Documentation extracted from TickTick Developer Portal - https://developer.ticktick.com*

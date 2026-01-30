# Product Guidelines: TickTick MCP Server

## Communication Style

### Tone
- **Concise and functional** - Responses should be brief and direct, focused on task completion status
- Avoid unnecessary verbosity or conversational filler
- Prioritize clarity over friendliness

### Response Format
- Use simple, scannable output formats
- Task lists should use consistent symbols: `✓` for completed, `○` for pending
- Include relevant identifiers (task ID, project name) for reference
- Keep success messages to one line when possible

**Examples:**
```
# Good
Task created: Buy groceries (ID: abc123)

# Avoid
Great! I've successfully created your task "Buy groceries" in the Shopping project. The task ID is abc123 for your reference.
```

## Error Handling

### Principles
- **Clear and actionable** - Every error should explain what went wrong and how to fix it
- Provide context that helps users self-correct
- List available options when a lookup fails

### Error Message Format
```
[What failed]. [Available alternatives or fix suggestion]
```

**Examples:**
```
# Good
Project 'Work' not found. Available projects: Inbox, Personal, Shopping

# Good
Task 'Meeting notes' not found in project 'Personal'

# Avoid
Error: Invalid project
```

## API Design Guidelines

### Tool Naming
- Use **snake_case** for all tool names
- Start with an **action verb** describing the operation
- Keep names concise but descriptive

**Naming Pattern:** `{verb}_{resource}`

| Verb | Usage |
|------|-------|
| `create_` | Add new resources |
| `list_` | Retrieve multiple resources |
| `update_` | Modify existing resources |
| `delete_` | Remove resources |
| `complete_` | Mark tasks as done |

**Examples:** `create_task`, `list_projects`, `update_task`, `complete_task`, `delete_task`

### Parameter Design
- Use human-readable identifiers (names) over internal IDs when possible
- Make `project_name` explicit rather than defaulting silently
- Use sensible defaults that match TickTick conventions (e.g., "Inbox" as default project)
- Keep required parameters minimal; use optional parameters for advanced features

### Task Identification
- **Primary method:** Identify tasks by title and project name
- Case-insensitive matching for user convenience
- When ambiguous, return clear error with available options

## Data Formatting

### Dates
- Accept dates in `YYYY-MM-DD` format for input
- Display dates in human-readable format when returning data

### Priority Levels
- Use TickTick's native priority values: 0 (None), 1 (Low), 3 (Medium), 5 (High)
- Display priority as human-readable labels: `[HIGH]`, `[MEDIUM]`, `[LOW]`

### Recurrence Rules
- Accept standard RRULE format (e.g., `RRULE:FREQ=MONTHLY;INTERVAL=3`)
- Document common patterns in tool descriptions

## Security Guidelines

- Never log or expose OAuth tokens in responses
- Store credentials only in environment variables or secure token cache
- Validate all user input before API calls
- Handle API rate limits gracefully with clear messaging

## Future Feature Guidelines

When adding new capabilities:
1. Follow existing naming conventions
2. Maintain backward compatibility with existing tools
3. Prefer extending existing tools over creating new ones when appropriate
4. Document all parameters with clear descriptions and examples

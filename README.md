# TickTick MCP Server (Python)

A robust MCP server for TickTick based on the `ticktick-py` library.

## Setup

1. **Credentials:**
   Create a `.env` file based on `.env.example`. You need your TickTick username/password and API credentials from the [TickTick Developer Center](https://developer.ticktick.com/manage).

2. **Installation:**
   ```bash
   uv pip install -e .
   ```

3. **Usage with Claude/Gemini:**
   Add this to your MCP config:
   ```json
   {
     "mcpServers": {
       "ticktick": {
         "command": "uv",
         "args": ["run", "--path", "/path/to/this/dir", "ticktick-mcp"]
       }
     }
   }
   ```

## Features
- Create tasks with full recurrence support (RRULE).
- List projects.
- Robust API handling via `ticktick-py`.

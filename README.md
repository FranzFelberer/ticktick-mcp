# TickTick MCP Server (Python)

A robust MCP server for TickTick based on the `ticktick-py` library.

## Features

- Create tasks with full recurrence support (RRULE)
- List, update, complete, and delete tasks
- List projects
- OAuth2 authentication via `ticktick-py`
- Docker support for self-hosted deployment

## Setup

### Option 1: Local Installation

1. **Credentials:**
   Create a `.env` file based on `.env.example`. You need your TickTick API credentials from the [TickTick Developer Center](https://developer.ticktick.com/manage).

2. **Installation:**
   ```bash
   uv pip install -e .
   ```

3. **First-time OAuth Authentication:**
   Run the server once locally to complete OAuth authentication. This will create a `.token-oauth` file.

4. **Usage with Claude/Gemini:**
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

### Option 2: Docker Deployment

Deploy the MCP server on your own infrastructure (VPS, home server) for remote access.

#### Prerequisites

- Docker and Docker Compose installed
- TickTick API credentials from [Developer Center](https://developer.ticktick.com/manage)
- Completed OAuth authentication (`.token-oauth` file)

#### Quick Start

1. **Create environment file:**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

2. **Build and start:**
   ```bash
   docker-compose up -d
   ```

3. **Verify health:**
   ```bash
   curl http://localhost:8080/health
   # Expected: {"status": "ok"}
   ```

#### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `TICKTICK_CLIENT_ID` | Yes | OAuth2 client ID from TickTick Developer Center |
| `TICKTICK_CLIENT_SECRET` | Yes | OAuth2 client secret |
| `TOKEN_CACHE_PATH` | No | Path to OAuth token file (default: `/app/data/.token-oauth`) |
| `HEALTH_PORT` | No | Port for health check endpoint (default: `8080`) |

#### OAuth Token Setup

The OAuth token must be generated locally first:

1. Run the server locally once to complete OAuth flow
2. Copy the generated `.token-oauth` file to your Docker volume:
   ```bash
   docker cp .token-oauth ticktick-mcp:/app/data/.token-oauth
   ```

   Or mount it directly in `docker-compose.yml`:
   ```yaml
   volumes:
     - ./.token-oauth:/app/data/.token-oauth:ro
   ```

#### Docker Compose Configuration

The default `docker-compose.yml` includes:

- **Health checks:** Automatic container health monitoring
- **Volume persistence:** OAuth tokens survive container restarts
- **Configurable ports:** Change via `HEALTH_PORT` environment variable
- **Restart policy:** Container auto-restarts unless manually stopped

#### Custom Port

To use a different health check port:

```bash
HEALTH_PORT=9090 docker-compose up -d
```

Or in your `.env` file:
```
HEALTH_PORT=9090
```

## Troubleshooting

### "No OAuth token found"

The OAuth token file is missing or invalid:
1. Complete OAuth authentication locally first
2. Ensure the token file is accessible in the container
3. Check `TOKEN_CACHE_PATH` environment variable

### Health check failing

1. Verify the container is running: `docker ps`
2. Check container logs: `docker logs ticktick-mcp`
3. Ensure port 8080 is not blocked by firewall

### Container not starting

1. Check Docker logs: `docker-compose logs`
2. Verify environment variables are set correctly
3. Ensure credentials are valid

## Development

### Running Tests

```bash
uv pip install -e ".[dev]"
uv run pytest tests/ -v
```

### Code Coverage

```bash
uv run pytest --cov=ticktick_mcp_py --cov-report=html
```

## License

MIT

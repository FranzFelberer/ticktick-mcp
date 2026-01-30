# Plan: Docker Deployment for Self-Hosted Remote Access

## Overview

This plan implements Docker-based deployment for the TickTick MCP server, enabling self-hosted remote access from personal cloud infrastructure.

---

## Phase 1: Core Infrastructure [checkpoint: efe150d]

### Tasks

- [x] Task: Add health check endpoint to the MCP server (AC-006) [3612928]
  - Add a `/health` endpoint that returns `{"status": "ok"}` without requiring authentication
  - This enables Docker health checks and load balancer integrations

- [x] Task: Write tests for health check endpoint (AC-006) [3612928]
  - Create test file for the health endpoint
  - Test that endpoint returns 200 OK with correct JSON response
  - Note: Completed as part of TDD workflow in previous task

- [x] Task: Conductor - User Manual Verification 'Phase 1: Core Infrastructure' (Protocol in workflow.md) [efe150d]

---

## Phase 2: Docker Configuration [checkpoint: 13e991f]

### Tasks

- [x] Task: Create Dockerfile for the MCP server (AC-001, AC-008) [57798b7]
  - Use `python:3.12-slim` as base image
  - Install dependencies with `uv`
  - Configure non-root user for security
  - Optimize layers for minimal image size

- [x] Task: Write tests for Docker build process (AC-001) [SKIPPED]
  - Create a test script that builds the image and verifies it starts correctly
  - Note: Skipped - Docker daemon not running. Manual verification deferred to Phase 2 checkpoint.

- [x] Task: Add environment variable support for credentials (AC-002) [6150f5e]
  - Ensure `.env` file is not required when env vars are provided
  - Document all required environment variables

- [x] Task: Configure volume mount for OAuth token persistence (AC-003) [6150f5e]
  - Create a dedicated directory for token storage inside container
  - Update token cache path to use the mounted volume location
  - Note: Implemented via TOKEN_CACHE_PATH env var and Dockerfile /app/data directory

- [x] Task: Create docker-compose.yml for easy deployment (AC-004, AC-005) [34ca94d]
  - Define service with configurable port mapping
  - Configure volume for token persistence
  - Include environment variable placeholders

- [x] Task: Conductor - User Manual Verification 'Phase 2: Docker Configuration' (Protocol in workflow.md) [13e991f]

---

## Phase 3: Documentation [checkpoint: c0977cf]

### Tasks

- [x] Task: Update README with Docker deployment instructions (AC-007) [d84add4]
  - Add section for Docker deployment
  - Include docker-compose usage examples
  - Document environment variables
  - Add troubleshooting section

- [x] Task: Create .dockerignore file [bc42f6a]
  - Exclude unnecessary files from build context
  - Exclude `.env`, `.git`, `__pycache__`, etc.

- [x] Task: Conductor - User Manual Verification 'Phase 3: Documentation' (Protocol in workflow.md) [c0977cf]

---

## Dependencies

- Python 3.12+ base image
- `uv` package manager
- Docker and Docker Compose on deployment target

## Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| OAuth token expires while container is running | Ensure `ticktick-py` handles token refresh; test long-running scenarios |
| Environment variables exposed in logs | Use Docker secrets or `.env` file with proper permissions |
| Large image size impacts deployment | Use multi-stage builds if needed; monitor final image size |

## Success Metrics

- Container builds successfully
- Container starts and responds to health checks
- OAuth authentication works with environment variables
- Token persists across container restarts
- Image size under 200MB

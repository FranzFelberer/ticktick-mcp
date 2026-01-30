# Spec: Docker Deployment for Self-Hosted Remote Access

## Problem

Currently, the TickTick MCP server must be installed and run locally on each machine where it's needed. This creates friction for users who want to access their AI-powered task management from multiple devices or who prefer not to install development tools on their primary machines. A Docker-based deployment would allow users to self-host the MCP server on personal cloud infrastructure (VPS, home server) and connect to it remotely.

## Requirements

- Create a production-ready Dockerfile for the MCP server
- Support environment variable configuration for credentials
- Provide secure token storage that persists across container restarts
- Include health check endpoint for container orchestration
- Document deployment process for common platforms
- Ensure the container can handle OAuth token refresh

## Acceptance Criteria

- [x] **AC-001**: A `Dockerfile` exists that builds a working container image based on `python:3.12-slim`
- [x] **AC-002**: The container can be configured via environment variables (`TICKTICK_CLIENT_ID`, `TICKTICK_CLIENT_SECRET`)
- [x] **AC-003**: OAuth tokens are persisted in a Docker volume so they survive container restarts
- [x] **AC-004**: A `docker-compose.yml` file exists for easy single-command deployment
- [x] **AC-005**: The container exposes the MCP server on a configurable port
- [x] **AC-006**: A health check endpoint exists that returns server status without requiring authentication
- [x] **AC-007**: Documentation exists in README explaining Docker deployment steps
- [x] **AC-008**: The container image size is optimized (under 200MB)

## Out of Scope

- Multi-user authentication (single-user deployment only)
- Kubernetes deployment manifests
- Automatic SSL/TLS certificate management
- CI/CD pipeline for automated builds
- Container registry publishing

## Status

- **Created**: 2026-01-30
- **Approved**: 2026-01-30
- **Implemented**: 2026-01-30
- **Verified**: 2026-01-30

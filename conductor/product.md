# Product Guide: TickTick MCP Server

## Vision

A robust MCP (Model Context Protocol) server that bridges AI assistants with TickTick, empowering individual productivity enthusiasts to manage their tasks, habits, and schedules through natural conversation with AI.

## Problem

Managing tasks effectively requires constant context-switching between AI assistants and task management apps. Users want to leverage AI capabilities for organizing their work but lack seamless integration between their AI tools and their task management system. Additionally, running MCP servers locally creates friction and limits accessibility across devices.

## Goals

1. **Full Task Management:** Provide comprehensive CRUD operations (create, read, update, delete) for tasks, enabling AI assistants to fully manage a user's TickTick workspace.

2. **Intelligent Organization:** Enable AI assistants to help users organize and prioritize their work through smart suggestions, context-aware due date recommendations, and workload balancing.

3. **Automation:** Automate routine task creation and maintenance, reducing manual effort for recurring workflows and habits.

4. **Remote Accessibility:** Offer a Docker-based deployment model for self-hosting on personal cloud infrastructure, eliminating the need for local installation and enabling access from any device.

## Target Users

**Individual Productivity Enthusiasts**
- Daily users of AI assistants (Claude, Gemini, etc.)
- TickTick power users seeking deeper AI integration
- People who want to manage tasks through natural language conversation
- Users comfortable with self-hosting Docker containers on personal infrastructure

## Core Capabilities

### Current (Implemented)
- Create tasks with title, description, priority, due date, and recurrence rules (RRULE)
- List all projects in TickTick
- List tasks filtered by project
- Update existing tasks
- Mark tasks as complete
- Delete tasks
- OAuth2 authentication with TickTick API

### Future Enhancements
- **Smart Suggestions:** Context-aware task recommendations and intelligent due date suggestions based on workload and patterns
- **Habit Tracking:** Integration with TickTick's habit tracking features for routine management
- **Calendar Awareness:** Scheduling intelligence that considers existing calendar events for better task planning
- **Docker Deployment:** Containerized server for easy self-hosting on personal cloud infrastructure (VPS, home server)

## Out of Scope

- Multi-user SaaS deployment
- Mobile app development
- Direct calendar integration (beyond TickTick's native features)
- Task management for platforms other than TickTick

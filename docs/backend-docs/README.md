# LegalMind Backend Documentation

## Overview

This directory contains comprehensive documentation for all backend services and agents in the LegalMind Courtroom Simulator system.

## Documentation Structure

### Services Documentation
- **[Parser Service](./01-parser-service.md)** - Document parsing and entity extraction
- **[Role Assignment Service](./02-role-assignment-service.md)** - Agent role allocation and pool management
- **[Agent Orchestrator Service](./03-agent-orchestrator-service.md)** - Courtroom debate coordination
- **[Video Generator Service](./04-video-generator-service.md)** - AI-powered video generation
- **[Report Generator Service](./05-report-generator-service.md)** - PDF report creation
- **[API Gateway](./06-api-gateway.md)** - Frontend-backend interface

### Agent Documentation
- **[Fixed Agents](./agents/fixed-agents.md)** - Judge, Prosecutor, Defense Attorney
- **[Dynamic Agents](./agents/dynamic-agents.md)** - Witnesses, Experts, Victims
- **[Legal Reference Engine](./agents/legal-reference-engine.md)** - Legal knowledge retrieval

### Architecture Documentation
- **[System Architecture](./architecture/system-architecture.md)** - High-level system design
- **[Data Flow](./architecture/data-flow.md)** - Request/response patterns
- **[Database Schema](./architecture/database-schema.md)** - Firestore and BigQuery schemas
- **[API Contracts](./architecture/api-contracts.md)** - Service interfaces

### Workflow Documentation
- **[Complete User Flow](./workflows/complete-user-flow.md)** - End-to-end process
- **[Debate Flow](./workflows/debate-flow.md)** - 5-stage courtroom procedure
- **[Auto-Trigger System](./workflows/auto-trigger-system.md)** - Video/report generation

## Quick Reference

### Service URLs (Production)
```
Frontend:           https://legalmind-frontend-201655262895.us-central1.run.app
API Gateway:        https://api-gateway-201655262895.us-central1.run.app
Parser:             https://parser-service-etgrm7uwsa-uc.a.run.app
Role Assignment:    https://role-assignment-201655262895.us-central1.run.app
Agent Orchestrator: https://agent-orchestrator-201655262895.us-central1.run.app
Video Generator:    https://video-generator-201655262895.us-central1.run.app
Report Generator:   https://report-generator-etgrm7uwsa-uc.a.run.app
```

### AI Models Used
- **Gemini 2.5 Pro**: Complex legal reasoning (Judge, Prosecutor, Defense)
- **Gemini 2.5 Flash**: Fast processing (Parsing, Witnesses, Experts)
- **Veo 3.1 Fast**: Video generation (8-second verdict clips)

### Key Technologies
- **Framework**: FastAPI (Python)
- **Cloud Platform**: Google Cloud Run
- **Databases**: Firestore (real-time), BigQuery (legal knowledge)
- **Storage**: Google Cloud Storage
- **Communication**: REST APIs, WebSocket, Direct HTTP

## Getting Started

1. **For Developers**: Start with [System Architecture](./architecture/system-architecture.md)
2. **For API Integration**: See [API Contracts](./architecture/api-contracts.md)
3. **For Understanding Agents**: Read [Fixed Agents](./agents/fixed-agents.md) and [Dynamic Agents](./agents/dynamic-agents.md)
4. **For Workflow Understanding**: Check [Complete User Flow](./workflows/complete-user-flow.md)

## Documentation Conventions

- **Requirements References**: Each section includes requirement IDs (e.g., Req 2.1)
- **Code Examples**: Actual production code snippets included
- **Diagrams**: Mermaid diagrams for visual representation
- **Performance Metrics**: Real production timing data

## Contributing

When updating documentation:
1. Keep code examples synchronized with actual implementation
2. Update diagrams when architecture changes
3. Include requirement references for traceability
4. Add performance metrics from production monitoring

---

*Last Updated: Current Session*
*Documentation Version: 3.0.0*
*System Status: Production Ready*

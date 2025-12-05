# Architecture Overview - World Generation API

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Application                  │
│                      (app/main.py)                      │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────────────┐
│                      API Layer                           │
│                   (app/api/routes.py)                    │
│  • POST /api/generate_world                              │
│  • POST /api/propose_events                              │
│  • GET  /api/snapshots                                   │
│  • GET  /api/current_world                               │
└───────┬───────────────────────────────────┬──────────────┘
        │                                   │
        ▼                                   ▼
┌──────────────────┐            ┌──────────────────────┐
│  AI Agents       │            │  Controllers         │
│  (app/agents/)   │            │  (app/controllers/)  │
├──────────────────┤            ├──────────────────────┤
│ WorldDesigner    │            │ NarrativeController  │
│ ContentBuilder   │            │  • Rule validation   │
│ EventsAgent      │            │  • Logic checks      │
└──────┬───────────┘            └──────┬───────────────┘
       │                               │
       └───────────────┬───────────────┘
                       ▼
            ┌──────────────────────┐
            │   Services Layer     │
            │ (app/services/)      │
            ├──────────────────────┤
            │ SnapshotService      │
            │  • Versioning        │
            │  • Rollback          │
            └──────────┬───────────┘
                       ▼
            ┌──────────────────────┐
            │   Data Layer         │
            │ (app/models.py)      │
            ├──────────────────────┤
            │ WorldSnapshot        │
            │ Event                │
            └──────────┬───────────┘
                       ▼
            ┌──────────────────────┐
            │   Database           │
            │   (SQLite)           │
            └──────────────────────┘
```

## Core Components

### AI Agents (`app/agents/`)

**WorldDesigner** - Generates complete world structure (regions, cities, resources, factions)  
**ContentBuilder** - Enriches world data and generates event proposals  
**EventsAgent** - Proposes logical events based on world state

All agents use OpenAI API (GPT-4o-mini) with structured JSON responses and fallback logic.

### Controllers (`app/controllers/`)

**NarrativeController** - Validates events against 3 rules:
1. Target exists (region/city/faction must exist in world)
2. No negative population (population changes can't go below zero)
3. Logical effects (event effects must match event type)

### Services (`app/services/`)

**SnapshotService** - Manages world state versioning:
- Automatic incremental version numbers
- Complete world state stored as JSON
- Rollback capability to any version

### Data Models (`app/models.py`)

**WorldSnapshot** - Stores world state with version number  
**Event** - Stores event proposals linked to snapshots

## Data Flow

### World Generation
```
Client → API → WorldDesigner → ContentBuilder → SnapshotService → Database
```

### Event Proposal
```
Client → API → SnapshotService (get latest) → EventsAgent → NarrativeController → Response
```

## Technology Stack

- **FastAPI** - Web framework
- **SQLAlchemy (async)** - Database ORM
- **SQLite** - Database (upgradable to PostgreSQL)
- **OpenAI API** - AI generation (GPT-4o-mini)
- **Pydantic** - Data validation

## Design Principles

1. **Separation of Concerns** - Each layer has a single responsibility
2. **Extensibility** - Easy to add agents, rules, or endpoints
3. **Reliability** - Fallback logic and error handling throughout
4. **Performance** - Async/await for all I/O operations

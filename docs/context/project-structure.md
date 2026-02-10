# Project Structure

> Directory layout, file organization, and module purposes

## Directory Tree

```
ai-sales-copilot/
├── app/                           # FastAPI application (webhook receiver)
│   ├── __init__.py
│   ├── main.py                    # FastAPI app entry point
│   ├── database.py                # SQLAlchemy models and DB setup
│   ├── models/                    # Pydantic data models
│   │   ├── __init__.py
│   │   └── salesforce.py          # 455 Salesforce Opportunity fields
│   ├── webhooks/                  # Webhook endpoint routers
│   │   ├── __init__.py
│   │   └── salesforce.py          # POST /webhooks/salesforce/opportunity
│   └── services/                  # Application-specific services
│       ├── webhook_orchestrator.py      # Main orchestration logic
│       ├── slack_channel_manager.py     # Slack channel CRUD
│       ├── salesforce_enricher.py       # Fetch missing SF data
│       ├── gong_summarizer.py           # Gong call aggregation
│       ├── slack_history_fetcher.py     # Conversation continuity
│       ├── update_message_builder.py    # AI message generation
│       └── slack_sender.py              # Post to Slack
│
├── services/                      # External integration services (reusable)
│   ├── __init__.py
│   ├── salesforce.py              # Salesforce API client
│   ├── gong.py                    # Gong API client
│   ├── slack.py                   # Slack SDK wrapper
│   ├── gemini.py                  # Google Gemini AI client
│   ├── sales_stage_extractor.py   # Parse sales guide for stage requirements
│   ├── cognism.py                 # Cognism enrichment API
│   ├── dns_tech_stack.py          # DNS-based tech detection
│   ├── outreach.py                # Outreach.io integration
│   ├── perplexity.py              # Perplexity AI (future)
│   └── progress_manager.py        # Deal progress tracking
│
├── scripts/                       # Utility scripts
│   ├── discover_opportunity_fields.py   # Salesforce field explorer
│   ├── test_stage_extractor.py          # Test sales stage guide parser
│   ├── test_stage_guide_integration.py  # Test end-to-end AI integration
│   └── test_stage_guide_loading.py      # Test stage guide loading
│
├── data/                          # Database and data files
│   └── copilot.db                 # SQLite database (created on first run)
│
├── docs/                          # Documentation
│   ├── context/                   # Context management files
│   │   ├── problem-context.md
│   │   ├── architecture.md
│   │   ├── techstack.md
│   │   ├── project-structure.md   # This file
│   │   ├── getting-started.md
│   │   ├── integrations.md
│   │   ├── webhook-flow.md
│   │   ├── coding-conventions.md
│   │   └── deployment.md
│   ├── professional_reference/    # Sales methodology and guides
│   │   └── sales_guide.md         # Full Torq Sales Cycle (7 stages)
│   └── STAGE_GUIDE_INTEGRATION.md # How AI uses sales guide for assessments
│
├── closer-bot-docs/               # Original project planning docs
│   ├── 00-project-overview.md
│   ├── 01-mvp-definition.md
│   ├── phases/                    # Phase-specific planning
│   │   ├── 02-phase-1-multi-stage-coverage.md
│   │   ├── 02-phase-2-proactive-intelligence.md
│   │   └── 03-phase-3-autonomous-actions.md
│   └── salesforce-opp-fields.md
│
├── .venv/                         # Virtual environment (not in git)
├── venv/                          # Alternative venv location (legacy)
│
├── config.py                      # Configuration loader (env vars)
├── main.py                        # Alternative entry point (empty)
├── requirements.txt               # Python dependencies
│
├── .env                           # Environment variables (not in git)
├── .env.example                   # Template for .env
├── .salesforce_tokens.json        # SF OAuth tokens (not in git)
│
├── CLAUDE.md                      # Project context (this system)
├── WEBHOOK_SETUP.md               # Webhook configuration guide
├── WEBHOOK_IMPLEMENTATION_SUMMARY.md  # Implementation details
│
├── *.log                          # Log files (not in git)
│   ├── server.log
│   ├── ngrok.log
│   └── localtunnel.log
│
└── .idea/                         # PyCharm project settings
```

## Key Directories Explained

### `/app` - FastAPI Application

**Purpose**: The webhook receiver and main application logic

**Structure Philosophy**:
- `main.py` - Entry point, app initialization, global exception handlers
- `webhooks/` - Endpoint routers (thin layer, delegate to services)
- `services/` - Business logic specific to webhook processing
- `models/` - Pydantic models for data validation
- `database.py` - SQLAlchemy ORM models

**Design Pattern**: Layered architecture
1. **Router Layer** (`webhooks/`) - HTTP endpoints
2. **Service Layer** (`services/`) - Business logic
3. **Data Layer** (`database.py`) - Database access

### `/services` - External Integrations

**Purpose**: Reusable clients for external APIs

**Why Separate from `/app/services`?**
- These services can be used outside the webhook flow
- Example: CLI tools, background jobs, testing
- Cleaner separation of concerns

**Structure Philosophy**:
- Each integration is a separate file
- Consistent interface: classes with async methods
- No dependencies on FastAPI or database

**Example**: `services/salesforce.py` can be imported by:
- `app/services/salesforce_enricher.py` (webhook flow)
- `scripts/discover_opportunity_fields.py` (CLI tool)
- Future background jobs

### `/scripts` - Utilities

**Purpose**: CLI tools for development, debugging, maintenance

**Current Scripts**:
- `discover_opportunity_fields.py` - Explore Salesforce fields

**Future Scripts**:
- Database migration runner
- Data backfill tools
- Webhook replay utility

### `/data` - Data Storage

**Purpose**: Persistent data files (database, cache, etc.)

**Current Files**:
- `copilot.db` - SQLite database

**Future Files**:
- `cache/` - File-based cache (if needed)
- `exports/` - Data exports for analysis

### `/docs/context` - Context Management

**Purpose**: Organized project documentation

**Philosophy** (from context-manager skill):
- Each file covers ONE aspect
- CLAUDE.md is the map (< 200 lines)
- Detail lives in separate files
- Regular updates as code evolves

### `/closer-bot-docs` - Original Planning

**Purpose**: Product and phase planning documentation

**Files**:
- `00-project-overview.md` - Vision, problem, metrics
- `01-mvp-definition.md` - MVP scope (now outdated, see phases)
- `phases/` - Detailed phase breakdowns

**Note**: This is product/planning docs. For technical docs, see `/docs/context`.

## Key Files Explained

### Root Level

**`config.py`** - Configuration management
- Loads environment variables from `.env`
- Singleton `Config` class
- Used by all services for credentials

**`requirements.txt`** - Python dependencies
- Generated with `pip freeze`
- Pin major + minor versions for stability

**`.env`** - Environment variables (SECRET, not in git)
- API keys and credentials
- Use `.env.example` as template

**`.env.example`** - Template for `.env`
- Shows required environment variables
- Safe to commit (no secrets)

**`.salesforce_tokens.json`** - OAuth tokens (not in git)
- Created automatically by Salesforce client
- Cached tokens to avoid re-authentication

### Application Files

**`app/main.py`** - FastAPI application
- Creates FastAPI app instance
- Registers webhook routers
- Lifespan events (startup/shutdown)
- Global exception handling
- Health check endpoints

**`app/database.py`** - Database layer
- SQLAlchemy engine and session
- Database models (OpportunityChannelMapping, WebhookEvent, etc.)
- Database initialization

**`app/models/salesforce.py`** - Salesforce data model
- Pydantic model with ALL 455 Opportunity fields
- Type validation
- Field aliases (SF naming → Python naming)
- Used for webhook payload parsing

**`app/webhooks/salesforce.py`** - Webhook router
- `POST /webhooks/salesforce/opportunity` - Receive webhooks
- `GET /webhooks/salesforce/events` - List events (debugging)
- Minimal logic - delegates to orchestrator

**`app/services/webhook_orchestrator.py`** - Main orchestration
- Coordinates entire webhook → Slack flow
- Calls all integration services in sequence
- Error handling and logging
- This is the "brain" of the system

### Service Files

**`services/salesforce.py`** - Salesforce API client
- OAuth authentication
- Query opportunities, contacts, history
- Fetch metadata

**`services/gong.py`** - Gong API client
- Search calls by account/opportunity
- Fetch call details and AI summaries
- Rate limit handling

**`services/slack.py`** - Slack SDK wrapper
- Create channels
- Post messages (Block Kit)
- Fetch channel history
- Invite users

**`services/gemini.py`** - Gemini AI client
- Generate text with prompts
- Handle API errors and retries
- Stage-aware assessments using sales guide
- Used by `update_message_builder.py`

**`services/sales_stage_extractor.py`** - Sales guide parser
- Parses `docs/professional_reference/sales_guide.md`
- Maps Salesforce stage names to guide sections
- Extracts entry/exit conditions, required fields, red flags
- Provides stage-specific context to AI
- Allows non-technical updates to sales methodology

## Naming Conventions

### Files
- `snake_case.py` for Python files
- `kebab-case.md` for documentation

### Classes
- `PascalCase` for classes
- Example: `WebhookOrchestrator`, `SalesforceEnricher`

### Functions/Methods
- `snake_case` for functions and methods
- Example: `process_webhook()`, `fetch_opportunity()`

### Constants
- `UPPER_SNAKE_CASE` for constants
- Example: `SALESFORCE_BASE_URL`, `MAX_RETRIES`

### Database Tables
- `snake_case` for table names
- Plural for tables: `webhook_events`, `opportunity_channel_mappings`

## Import Patterns

### Absolute Imports (Preferred)
```python
from app.services.webhook_orchestrator import WebhookOrchestrator
from services.salesforce import SalesforceService
from app.database import get_db, WebhookEvent
```

### Relative Imports (Avoid)
```python
# ❌ Don't use relative imports
from ..services import webhook_orchestrator
from . import database
```

### Why Absolute?
- More explicit and clear
- Works from any location
- Better IDE support

## Module Organization

### Service Classes Pattern
```python
# services/example.py

class ExampleService:
    """Service for X integration"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = ...  # Initialize client

    async def fetch_data(self, id: str) -> dict:
        """Fetch data from external API"""
        # Implementation
        pass
```

### Router Pattern
```python
# app/webhooks/example.py

from fastapi import APIRouter, BackgroundTasks

router = APIRouter(prefix="/webhooks/example")

@router.post("/endpoint")
async def receive_webhook(payload: dict, background_tasks: BackgroundTasks):
    # Validate
    # Save to DB
    # Queue background task
    # Return 200 OK
    pass
```

## Related Documentation

- [architecture.md](architecture.md) - How components fit together
- [coding-conventions.md](coding-conventions.md) - Code style guide
- [getting-started.md](getting-started.md) - How to navigate the codebase

---
Last updated: 2026-02-10

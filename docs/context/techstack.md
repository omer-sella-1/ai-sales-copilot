# Technology Stack

> Technologies, frameworks, libraries, and why they were chosen

## Core Technologies

### Python 3.10
**Why**: Project language
- Excellent async/await support for I/O-bound workloads
- Rich ecosystem for APIs, AI, and data processing
- FastAPI and SQLAlchemy are Python-native
- Team familiarity

**Version**: 3.10+ (f-strings, type hints, match statements)

### FastAPI 0.109.0
**Why**: Modern async web framework for webhooks
- Built-in async support (critical for webhook processing)
- Automatic OpenAPI documentation
- Pydantic integration for data validation
- Fast development with type hints
- ASGI server (Uvicorn) for high concurrency

**Alternatives Considered**:
- Flask: Lacks native async, older ecosystem
- Django: Too heavy for our use case
- Express.js (Node): Would require different language

### SQLAlchemy 2.0.25 + SQLite
**Why**: ORM and database for state management
- **SQLAlchemy**: Type-safe ORM, excellent async support
- **SQLite**: Zero-config, single file, perfect for Phase 1
  - No separate database server needed
  - Easy backup (just copy file)
  - Will migrate to PostgreSQL in Phase 2+

**Database Location**: `data/copilot.db`

**Models**:
- OpportunityChannelMapping - Channel ↔ Opportunity links
- WebhookEvent - Audit log
- ProcessingLog - Debugging trail
- SlackMessage - Message history

### Uvicorn 0.27.0
**Why**: ASGI server for FastAPI
- High performance async server
- Production-ready
- Graceful shutdown
- `--reload` flag for development

## AI & LLM

### Google Gemini AI
**Why**: LLM for intelligent opportunity analysis
- Competitive pricing vs OpenAI
- Good performance on reasoning and summarization
- Handles long context (important for Gong transcripts)
- API stability and structured output support

**Models Used**:
- **gemini-2.0-flash**: Smart completion for complex reasoning (opportunity analysis)
- **gemini-1.5-flash**: Fast completion for quick summaries and extractions

**Usage**:
- Analyze opportunity data (455 fields) + Gong AI + Slack context
- Generate deal health assessments with MEDDICC analysis
- Identify risks, red flags, and blockers
- Recommend specific, actionable next steps
- Output in Slack mrkdwn format for clean rendering

**Implementation**:
- Core service: `services/gemini.py`
- Integration: `app/services/update_message_builder.py`
- Retry logic: 3 attempts with exponential backoff
- Timeout: 90 seconds

**Fallback Strategy**: If AI fails, use basic template with raw data (stage, amount, MEDDICC scores)

## External Integrations

### Salesforce (simple-salesforce 1.12.4)
**Why**: CRM and source of truth for opportunities
- `simple-salesforce` library handles OAuth, queries, metadata
- Supports both sandbox and production
- Token refresh logic built-in

**Authentication**: OAuth 2.0 (username-password flow)

**Key APIs Used**:
- Query opportunities and fields
- Fetch contacts and history
- Describe metadata (for 455 fields)

### Slack SDK (slack-sdk 3.26.2)
**Why**: Output destination for bot messages
- Official Slack Python SDK
- Supports Bot Token authentication
- Block Kit for rich messages
- Channel management APIs

**Authentication**: Bot Token (`xoxb-...`)

**Required Permissions**:
- `channels:manage` - Create channels
- `channels:write` - Set topics
- `chat:write` - Post messages
- `channels:history` - Read message history
- `users:read` - Get user info for invitations

### Gong API
**Why**: Call transcripts and AI summaries
- No official Python SDK, using `httpx` directly
- Basic auth with access key + secret
- Graceful failure (continue if unavailable)

**Key APIs Used**:
- Search calls by account/opportunity
- Fetch call details and AI summaries
- List calls in date range

### Additional Services
- **Cognism**: Contact enrichment (B2B data)
- **DNS Tech Stack**: Detect technologies from domain
- **Outreach**: Email sequence automation
- **Perplexity**: Web research (future)

## HTTP Clients

### httpx 0.27.0
**Why**: Primary HTTP client for external APIs
- Async/await native support
- Similar API to requests (familiar)
- HTTP/2 support
- Connection pooling
- Better timeout handling than requests

**Usage**: Gong, Cognism, DNS services

### aiohttp 3.9.1
**Why**: Alternative async HTTP client
- Used in some services (legacy)
- Will consolidate to httpx over time

## Data Validation

### Pydantic 2.5.3
**Why**: Data validation and serialization
- FastAPI's native validation layer
- Type-safe models with validation
- `app/models/salesforce.py` uses Pydantic for 455 fields
- Automatic JSON serialization/deserialization
- Clear error messages

**Key Features Used**:
- Field aliases (e.g., `Amount__c` → `amount`)
- Optional fields (webhooks may have partial data)
- Custom validators
- Nested models

### pydantic-settings 2.1.0
**Why**: Environment variable management
- Type-safe config loading from `.env`
- Validation of required env vars
- Used in `config.py`

## Supporting Libraries

### Logging
- **python-json-logger 2.0.7**: Structured JSON logs for production
- Built-in `logging` module for development

### Utilities
- **python-dotenv 1.0.0**: Load `.env` files
- **python-dateutil 2.8.2**: Date parsing and manipulation
- **tenacity 8.2.0**: Retry logic with exponential backoff

### Testing (Phase 2)
- **pytest 7.4.4**: Test framework
- **pytest-asyncio 0.23.3**: Async test support
- **pytest-cov 4.1.0**: Code coverage
- **httpx-mock 0.20.0**: Mock HTTP requests

### Development Tools
- **black 23.12.1**: Code formatter (opinionated, consistent)
- **isort 5.13.2**: Import sorting
- **flake8 7.0.0**: Linting (PEP 8 compliance)
- **mypy 1.8.0**: Static type checking

## Development Environment

### Virtual Environment
- **Tool**: `venv` (Python built-in)
- **Location**: `.venv/` or `venv/`
- **Activation**: `source .venv/bin/activate`

### Package Management
- **Tool**: `pip` with `requirements.txt`
- **Lock File**: Not used yet (consider `pip-tools` or Poetry in Phase 2)

### IDE Support
- **PyCharm**: Project configured with `.idea/`
- **VSCode**: Works with Python extension

## Infrastructure (Phase 1)

### Deployment
- **Method**: Direct server deployment or Docker (TBD)
- **HTTPS**: Required for webhooks (ngrok/localtunnel for dev)
- **Process Manager**: `systemd` or `supervisor` (production)

### Tunneling (Local Development)
- **ngrok**: Expose localhost to internet for Salesforce webhooks
- **localtunnel**: Alternative tunneling service

### File Storage
- **Database**: `data/copilot.db` (SQLite file)
- **Logs**: `*.log` files in project root (temporary, will move to `/var/log`)

## Future Considerations (Phase 2+)

### Planned Migrations
- **Database**: SQLite → PostgreSQL (multi-user, better performance)
- **Queue**: Add Redis + Celery for background tasks
- **Cache**: Redis for Salesforce/Gong data
- **Monitoring**: Prometheus + Grafana
- **Deployment**: Docker + Kubernetes

### Libraries to Add
- **Alembic**: Database migrations (already in requirements.txt)
- **Redis**: Caching and queue backend
- **Celery**: Distributed task queue
- **Sentry**: Error tracking
- **Datadog/New Relic**: APM and monitoring

## Dependency Management

### Installation
```bash
pip install -r requirements.txt
```

### Updating Dependencies
```bash
# Check outdated packages
pip list --outdated

# Update specific package
pip install --upgrade package-name

# Regenerate requirements.txt
pip freeze > requirements.txt
```

### Security
- Regular dependency updates for security patches
- Monitor CVEs for Python packages
- Use `pip-audit` or Snyk for vulnerability scanning (future)

## Version Pinning Philosophy

**Current Approach**: Pin major + minor versions (e.g., `fastapi==0.109.0`)
- **Why**: Reproducible builds, avoid breaking changes
- **Trade-off**: Must manually update for security patches

**Future Approach**: Consider `pip-tools` for lock files
- Pin exact versions in `requirements.txt` (lock file)
- Specify ranges in `requirements.in` (source of truth)

## Related Documentation

- [architecture.md](architecture.md) - How these technologies fit together
- [integrations.md](integrations.md) - External API details
- [getting-started.md](getting-started.md) - Setup instructions

---
Last updated: 2026-02-10

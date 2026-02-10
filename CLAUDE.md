# AI Sales Copilot (Closer Bot)

> AI-powered sales orchestration layer that eliminates manual data gathering and provides real-time, stage-specific guidance to sales reps via Slack, based on MEDDIC methodology.

## Quick Reference

- **Problem**: Sales reps waste time manually gathering context from multiple tools (Salesforce, Gong, etc.) and lack proactive deal health visibility
- **Solution**: Automated context synthesis + AI-powered guidance delivered in dedicated Slack channels per opportunity
- **Tech Stack**: Python/FastAPI, Salesforce webhooks, Gong API, Slack SDK, Google Gemini AI, SQLite
- **Current Phase**: Phase 1 - Opportunity Context Hub with full lifecycle tracking

## Documentation

Detailed context is organized in `docs/context/`:

- [problem-context.md](docs/context/problem-context.md) - Vision, problem statement, success metrics, assumptions
- [architecture.md](docs/context/architecture.md) - System design, data flow, component relationships
- [techstack.md](docs/context/techstack.md) - Technologies, dependencies, versions, and why they were chosen
- [project-structure.md](docs/context/project-structure.md) - Directory layout, file organization, module purposes
- [getting-started.md](docs/context/getting-started.md) - Setup, configuration, local development workflow
- [integrations.md](docs/context/integrations.md) - External API integrations (Salesforce, Gong, Slack, Gemini)
- [webhook-flow.md](docs/context/webhook-flow.md) - How webhooks are processed from Salesforce to Slack
- [coding-conventions.md](docs/context/coding-conventions.md) - Code style, patterns, naming conventions
- [deployment.md](docs/context/deployment.md) - Deployment checklist, production setup, monitoring

## Common Tasks

### Local Development
```bash
# Activate virtual environment
source .venv/bin/activate  # or: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload --port 8000

# Test webhook endpoint
curl -X POST http://localhost:8000/webhooks/salesforce/opportunity \
  -H "Content-Type: application/json" \
  -d '{"event_type": "opportunity_created", "opportunity": {...}}'
```

### Testing Integrations
- **Salesforce**: Use `scripts/discover_opportunity_fields.py` to explore fields
- **Gong**: Service includes graceful failure handling
- **Slack**: Test channel creation with test opportunity data
- **Sales Stage Guide**: Use `scripts/test_stage_extractor.py` to test stage extraction

### Database Management
```bash
# Database location
data/copilot.db

# View webhook events
sqlite3 data/copilot.db "SELECT * FROM webhook_events ORDER BY created_at DESC LIMIT 10;"

# View channel mappings
sqlite3 data/copilot.db "SELECT * FROM opportunity_channel_mappings;"
```

## Key Design Principles

1. **Async Processing**: Webhooks return 200 OK immediately; processing happens in background
2. **Graceful Failures**: Continue processing if non-critical integrations (Gong) fail
3. **Idempotency**: Channel creation checks prevent duplicates; reuses existing channels
4. **Optimized Data Fetching**: Salesforce-first approach for Gong calls (direct ID lookup vs. search)
5. **AI-Powered Intelligence**: Gemini analyzes opportunity + Gong + Slack for smart insights
6. **Audit Trail**: All webhook events and processing steps logged to database
7. **AI Fallback**: If Gemini fails, post basic message with raw data

## Project Phases

**Current**: Phase 1 - Opportunity Context Hub
- ✅ Webhook receiver with all 455 Salesforce fields
- ✅ Auto-create Slack channels per opportunity
- ✅ Optimized Gong call discovery (Salesforce-first approach)
- ✅ AI-powered insights with Gemini 2.0 Flash
- ✅ Intelligent deal health assessments and MEDDICC analysis
- ✅ Stage change tracking with conversation continuity
- ✅ **Sales stage guide integration** - AI flags missing fields and red flags per stage

**Next**: Phase 2 - Proactive Intelligence (see `closer-bot-docs/phases/`)

## Important Files

- `app/main.py` - FastAPI application entry point
- `app/webhooks/salesforce.py` - Webhook endpoint router
- `app/services/webhook_orchestrator.py` - Main orchestration logic
- `app/models/salesforce.py` - Complete Salesforce Opportunity model (455 fields)
- `config.py` - Environment configuration
- `.env` - API keys and credentials (not in git)

## Related Documentation

- Phase planning: `closer-bot-docs/`
- Webhook setup: `WEBHOOK_SETUP.md`
- Implementation details: `WEBHOOK_IMPLEMENTATION_SUMMARY.md`
- **Sales stage guide integration**: `docs/STAGE_GUIDE_INTEGRATION.md`
- Sales cycle guide (editable): `docs/professional_reference/sales_guide.md`

---
Last updated: 2026-02-10

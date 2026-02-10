# System Architecture

> How the AI Sales Copilot is designed, component relationships, and data flow

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     CLOSER BOT                           │
│              (Orchestration & Intelligence)              │
└────┬─────────┬─────────┬─────────┬──────────┬──────────┘
     │         │         │         │          │
     ▼         ▼         ▼         ▼          ▼
  ┌────┐   ┌────┐   ┌────┐   ┌────┐     ┌────────┐
  │SFDC│   │Gong│   │Klue│   │Clay│     │Cognism │
  │    │   │    │   │    │   │    │     │DNS/etc │
  └────┘   └────┘   └────┘   └────┘     └────────┘
     │         │         │         │          │
     └─────────┴─────────┴─────────┴──────────┘
                       │
                       ▼
                  ┌────────┐
                  │ Slack  │
                  │(Output)│
                  └────────┘
```

## Core Design Principles

### 1. Event-Driven Architecture
- **Trigger**: Salesforce webhooks (opportunity created/changed)
- **Process**: Async background processing
- **Output**: Slack messages in dedicated channels

### 2. Orchestration Layer Pattern
- Bot doesn't own data, it **orchestrates** existing systems
- Each integration is a separate service module
- Fail gracefully when optional integrations unavailable

### 3. Async by Default
- Webhook returns 200 OK immediately (<100ms)
- Heavy lifting happens in background tasks
- Non-blocking I/O for all external APIs

### 4. Database as Coordination Hub
- Track opportunity ↔ Slack channel mappings
- Audit trail of all webhook events
- Processing logs for debugging
- Message history for context

## Component Breakdown

### Layer 1: Webhook Receiver (FastAPI)

**Purpose**: Accept Salesforce events and queue processing

**Components**:
- `app/main.py` - FastAPI application with lifespan management
- `app/webhooks/salesforce.py` - Webhook endpoint router

**Responsibilities**:
- Validate incoming webhook payloads
- Store raw event in database
- Queue background task
- Return 200 OK immediately

**Key Endpoints**:
- `POST /webhooks/salesforce/opportunity` - Receive webhook
- `GET /webhooks/salesforce/events` - List webhook events (debugging)
- `GET /health` - Health check

### Layer 2: Orchestration Service

**Purpose**: Coordinate the entire workflow from webhook to Slack message

**Component**: `app/services/webhook_orchestrator.py`

**Responsibilities**:
1. Parse webhook payload (handle all 455 Salesforce fields)
2. Enrich from Salesforce API if critical fields missing
3. Get or create Slack channel for opportunity
4. Fetch Gong call summaries (graceful failure)
5. Fetch Slack channel history for context continuity
6. Build AI-generated message with insights
7. Send message to Slack
8. Log all steps to database

**Error Handling**:
- Critical errors: Log and mark event as failed
- Non-critical errors (Gong): Log warning and continue
- AI errors: Fall back to basic message template

### Layer 3: Integration Services

**Purpose**: Abstract external API calls with consistent interface

#### Salesforce Service (`services/salesforce.py`)
- Authenticate with OAuth 2.0
- Query opportunity data and related objects
- Fetch contacts, history, field metadata
- Query Gong call IDs from junction table
- Token refresh handling

#### Gong Service (`services/gong.py`)
- Batch fetch calls by IDs (optimized approach)
- Fetch AI call summaries (brief, key points)
- Aggregate insights across multiple calls
- Rate limit handling
- Fallback to search if needed

#### Slack Service (`services/slack.py`)
- Create channels with naming convention: `opp-{sanitized-name}`
- Handle duplicate channel names (reuse existing)
- Set channel topics and descriptions
- Post messages (Block Kit format)
- Fetch channel history
- Invite users to channels (by email lookup)

#### Gemini Service (`services/gemini.py`)
- Generate AI-powered insights (gemini-2.0-flash)
- Analyze opportunity + Gong AI + Slack context
- **Stage-specific guidance**: Loads sales cycle requirements for current stage
- Produce intelligent deal health assessments
- Identify MEDDICC gaps and red flags
- **Flag missing fields**: Compare against stage requirements
- **Detect red flags**: Check for blockers defined in sales guide
- Recommend specific next steps based on stage
- Fallback to basic template on API errors

#### Sales Stage Extractor (`services/sales_stage_extractor.py`)
- Parse sales guide markdown (`docs/professional_reference/sales_guide.md`)
- Map Salesforce stage names to guide sections
- Extract stage-specific requirements (entry/exit conditions, required fields, red flags)
- Provide context to AI for stage-aware assessments
- Non-technical users can update sales guide without code changes

#### Additional Services
- `services/cognism.py` - Contact enrichment
- `services/dns_tech_stack.py` - Tech stack detection
- `services/outreach.py` - Email sequence integration
- `services/perplexity.py` - Web research (future)

### Layer 4: Database (SQLAlchemy + SQLite)

**Purpose**: Persistent state, audit trail, debugging

**Models** (`app/database.py`):

1. **OpportunityChannelMapping**
   - Links Salesforce Opportunity ID → Slack Channel ID
   - Prevents duplicate channel creation
   - Fast lookups on stage changes

2. **WebhookEvent**
   - Audit log of all webhooks received
   - Stores raw payload, status, error messages
   - Enables replay/debugging

3. **ProcessingLog**
   - Step-by-step processing details
   - What was fetched, what succeeded/failed
   - Timestamps for performance analysis

4. **SlackMessage**
   - Record of all messages sent
   - Message content, timestamp, reactions
   - Used for conversation context

**Database Location**: `data/copilot.db` (SQLite)

### Layer 5: Data Models (Pydantic)

**Purpose**: Type safety, validation, documentation

**Key Model**: `app/models/salesforce.py`
- Complete Salesforce Opportunity model
- All 455 fields (35 standard + 420 custom)
- Supports partial data from webhooks
- Field validation and type coercion

## Data Flow: Webhook to Slack

```
1. Salesforce → POST /webhooks/salesforce/opportunity
   ↓
2. Validate payload → Save to DB → Queue background task → Return 200 OK
   ↓
3. Background Task: Orchestrator.process_webhook()
   ↓
4. Parse opportunity data (455 fields)
   ↓
5. Check if critical fields missing
   ├─ YES → Fetch from Salesforce API → Merge data
   └─ NO → Continue
   ↓
6. Get or create Slack channel
   ├─ Check DB for existing mapping
   ├─ Create channel if new
   └─ Store mapping
   ↓
7. Fetch Gong call summaries (optimized)
   ├─ Get call IDs from Salesforce junction table
   ├─ Batch fetch calls by IDs from Gong
   ├─ Extract AI content (brief, key points)
   └─ Continue if fails (graceful failure)
   ↓
8. Fetch Slack channel history (if stage change)
   └─ Get recent messages for context continuity
   ↓
9. Load sales stage guide (NEW)
   ├─ Get opportunity's current stage
   ├─ Extract stage section from sales guide markdown
   ├─ Include entry/exit conditions, required fields, red flags
   └─ Pass to AI as context for stage-specific assessment
   ↓
10. Generate AI message (Gemini 2.0 Flash)
    ├─ Input: Opportunity (455 fields) + Gong AI + Slack + Stage Guide
    ├─ AI assesses deal health against stage requirements
    ├─ Flags missing required fields and red flags
    ├─ Output: AI insights in Slack mrkdwn format
    ├─ Format into Slack Block Kit blocks
    └─ Fallback: Basic template if AI fails
    ↓
11. Post message to Slack
    ├─ Send via Slack API
    ├─ Store in DB
    └─ Log success/failure
```

## Conversation Continuity Feature

**Challenge**: On stage changes, maintain context from previous discussions

**Solution**:
1. Fetch Slack channel message history (last N messages)
2. Pass to AI with prompt: "Extract decisions, blockers, action items"
3. Reference these in stage update message
4. Example: "Previously discussed: CFO concerned about pricing → Now recommend: Schedule CFO call"

**Implementation**:
- `app/services/slack_history_fetcher.py` - Fetch messages
- `app/services/update_message_builder.py` - Analyze with AI
- Prompt engineering: Extract structured insights from free-form text

## Scalability Considerations

### Current (Phase 1)
- **Target**: 10-50 active opportunities
- **Database**: SQLite (single file)
- **Deployment**: Single server
- **Bottleneck**: AI API rate limits

### Future (Phase 2+)
- **Target**: 1000+ active opportunities
- **Database**: PostgreSQL (multi-user)
- **Deployment**: Kubernetes with horizontal scaling
- **Queue**: Redis/Celery for background tasks
- **Caching**: Redis for Salesforce/Gong data

## Security & Privacy

### Data Handling
- All external data is temporary (not trained on)
- Slack channels are private by default
- Database encrypted at rest
- API keys in `.env` (never committed)

### Access Control
- Slack channel membership: Opportunity Owner + Manager only
- Webhook endpoint: Validate source IP (production)
- Database: File permissions restrict access

### Compliance
- SOC2 considerations for production
- GDPR: No PII stored beyond what's in Salesforce
- Audit trail: All webhook events logged

## Monitoring & Observability

### Health Checks
- `GET /health` - Service status
- Database connectivity check
- External API connectivity (optional)

### Logging
- Structured JSON logs (`python-json-logger`)
- Log levels: DEBUG (dev), INFO (prod)
- Correlation IDs for tracking events

### Metrics to Track
- Webhook processing latency (target: <10s)
- Webhook success rate (target: >95%)
- Gong API success rate
- AI generation success rate
- Channel creation success rate

## Related Documentation

- [techstack.md](techstack.md) - Technologies used
- [webhook-flow.md](webhook-flow.md) - Detailed webhook processing
- [integrations.md](integrations.md) - External API details

---
Last updated: 2026-02-10

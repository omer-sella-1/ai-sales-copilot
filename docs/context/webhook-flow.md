# Webhook Processing Flow

> Detailed step-by-step guide to how webhooks are processed from Salesforce to Slack

## Overview

This document traces the complete flow of a Salesforce webhook from receipt to Slack message posting.

**Trigger**: Salesforce sends webhook when opportunity is created or updated
**Output**: AI-powered message in dedicated Slack channel
**Duration**: ~5-15 seconds (async processing)
**Success Rate Target**: >95%

## Flow Diagram

```
┌──────────────┐
│  Salesforce  │ Opportunity created/changed
└──────┬───────┘
       │ HTTP POST /webhooks/salesforce/opportunity
       ▼
┌─────────────────────────────────────────────────────────┐
│ Step 1: Webhook Receiver (app/webhooks/salesforce.py)  │
│ - Validate payload structure                            │
│ - Return 200 OK immediately (<100ms)                    │
└──────┬──────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│ Step 2: Save to Database (app/database.py)             │
│ - Insert into webhook_events table                      │
│ - Status: "pending"                                      │
│ - Store raw payload                                      │
└──────┬──────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│ Step 3: Queue Background Task                           │
│ - FastAPI BackgroundTasks                               │
│ - Orchestrator.process_webhook()                        │
└──────┬──────────────────────────────────────────────────┘
       │
       ▼ [Background processing starts]
┌─────────────────────────────────────────────────────────┐
│ Step 4: Parse Opportunity Data                          │
│ - app/models/salesforce.py (Pydantic model)            │
│ - Validate 455 fields                                   │
│ - Handle partial data                                    │
└──────┬──────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│ Step 5: Check for Missing Data                          │
│ - app/services/salesforce_enricher.py                  │
│ - Critical fields: Name, Stage, Amount, Owner          │
│ - If missing → Fetch from Salesforce API               │
│ - Merge webhook + API data                             │
└──────┬──────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│ Step 6: Get or Create Slack Channel                     │
│ - app/services/slack_channel_manager.py                │
│ - Check DB: opportunity_channel_mappings               │
│ - If exists → Use existing channel                      │
│ - If new → Create channel, set topic, invite users     │
│ - Store mapping in DB                                   │
└──────┬──────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│ Step 7: Fetch Gong Call Summaries (Optional)           │
│ - app/services/gong_summarizer.py                      │
│ - Get call IDs from Salesforce junction table          │
│ - Batch fetch calls from Gong by IDs                   │
│ - Extract AI content (brief, key points)               │
│ - If fails → Continue without Gong (graceful)          │
└──────┬──────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│ Step 8: Fetch Slack History (Stage Changes Only)       │
│ - app/services/slack_history_fetcher.py                │
│ - Get last 50 messages from channel                     │
│ - Extract decisions, blockers, action items            │
│ - Provide context continuity                            │
└──────┬──────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│ Step 9: Load Sales Stage Guide (NEW)                   │
│ - services/sales_stage_extractor.py                    │
│ - Parse docs/professional_reference/sales_guide.md     │
│ - Extract stage-specific requirements                   │
│ - Entry/exit conditions, required fields, red flags    │
│ - Provide AI context for stage assessment              │
└──────┬──────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│ Step 10: Build AI Message                               │
│ - app/services/update_message_builder.py               │
│ - Input: Opportunity + Gong + Slack + Stage Guide      │
│ - Call Gemini AI for stage-aware analysis              │
│ - AI flags missing fields and red flags                │
│ - Generate Slack Block Kit message                      │
│ - If AI fails → Use fallback template                   │
└──────┬──────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│ Step 11: Post to Slack                                  │
│ - app/services/slack_sender.py                         │
│ - Post message with Block Kit                          │
│ - Store in slack_messages table                        │
│ - Log success/failure                                   │
└──────┬──────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│ Step 12: Update Database                                │
│ - Mark webhook_event as "completed" or "failed"        │
│ - Store processing logs                                 │
│ - Record timing metrics                                 │
└─────────────────────────────────────────────────────────┘
       │
       ▼
   [Done] ✓
```

## Step-by-Step Breakdown

### Step 1: Webhook Receiver

**File**: `app/webhooks/salesforce.py`
**Function**: `receive_opportunity_webhook()`

**What Happens**:
1. FastAPI receives HTTP POST request from Salesforce
2. Validate JSON payload structure
3. Extract `event_type` and `opportunity` fields
4. Return 200 OK immediately (Salesforce requires fast response)

**Duration**: <100ms

**Possible Errors**:
- `422 Unprocessable Entity`: Invalid JSON or missing required fields
- `500 Internal Server Error`: Database connection failed

**Code Example**:
```python
@router.post("/opportunity")
async def receive_opportunity_webhook(
    payload: dict,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    # Validate payload
    event_type = payload.get("event_type")
    opportunity = payload.get("opportunity")

    if not event_type or not opportunity:
        raise HTTPException(status_code=422, detail="Missing required fields")

    # Save to DB (Step 2)
    webhook_event = WebhookEvent(
        event_type=event_type,
        payload=payload,
        status="pending"
    )
    db.add(webhook_event)
    db.commit()

    # Queue background task (Step 3)
    background_tasks.add_task(process_webhook, webhook_event.id, db)

    return {"status": "accepted", "event_id": webhook_event.id}
```

### Step 2: Save to Database

**File**: `app/database.py`
**Model**: `WebhookEvent`

**What Happens**:
- Insert new row in `webhook_events` table
- Store: `event_type`, `payload` (JSON), `status` ("pending"), `created_at`
- Commit transaction
- This creates an audit trail for debugging

**Why Important**: If processing fails, we can replay from database

### Step 3: Queue Background Task

**Mechanism**: FastAPI `BackgroundTasks`

**What Happens**:
- Add `process_webhook()` to background task queue
- FastAPI manages task execution after response sent
- Prevents webhook timeout (Salesforce has 30s limit)

**Alternative Approaches** (Phase 2):
- Celery for distributed processing
- AWS Lambda for serverless
- Redis queue for better reliability

### Step 4: Parse Opportunity Data

**File**: `app/models/salesforce.py`
**Model**: `SalesforceOpportunity` (Pydantic)

**What Happens**:
- Parse webhook payload into typed Pydantic model
- Validate 455 fields (standard + custom)
- Handle optional fields (webhook may have partial data)
- Type coercion (e.g., string → float for Amount)

**Example**:
```python
opportunity = SalesforceOpportunity(**webhook_payload["opportunity"])

# Access validated data
opp_name = opportunity.Name
opp_stage = opportunity.StageName
opp_amount = opportunity.Amount  # Already a float
```

**Possible Errors**:
- `ValidationError`: Invalid data type for a field
- Missing critical field (handled in Step 5)

### Step 5: Salesforce Enrichment

**File**: `app/services/salesforce_enricher.py`
**Class**: `SalesforceEnricher`

**What Happens**:
1. Check if critical fields are present in webhook
   - Critical: `Id`, `Name`, `StageName`, `Amount`, `OwnerId`
2. If any missing → Query Salesforce API for full opportunity data
3. Merge webhook data + API data (webhook takes precedence)
4. Return enriched opportunity object

**Why Needed**:
- Salesforce webhooks may not include all fields
- Ensures we have data to build meaningful messages

**Code Example**:
```python
enricher = SalesforceEnricher(salesforce_client)
enriched_opp = await enricher.enrich_opportunity(opportunity)
```

**Duration**: 0-2 seconds (only if API call needed)

### Step 6: Slack Channel Management

**File**: `app/services/slack_channel_manager.py`
**Class**: `SlackChannelManager`

**What Happens**:
1. Check database: `opportunity_channel_mappings` table
   - Query: `SELECT channel_id WHERE opportunity_id = {opp_id}`
2. **If mapping exists** → Use existing channel
3. **If new opportunity**:
   - Generate channel name: `opp-{sanitized-name}`
   - Create private Slack channel
   - Set channel topic: `Amount: $X | Stage: Y`
   - Invite opportunity owner + manager
   - Save mapping to database

**Channel Naming**:
- Example: "Acme Corp - Enterprise Deal" → `opp-acme-corp-enterprise-deal`
- Rules: Lowercase, alphanumeric + hyphens, max 80 chars

**Duration**: 1-3 seconds (if creating new channel)

**Idempotency**: Check DB before creating prevents duplicates

### Step 7: Gong Integration (Optional)

**File**: `app/services/gong_summarizer.py`
**Class**: `GongSummarizer`

**What Happens** (Optimized Salesforce-First Approach):
1. Get `AccountId` from opportunity
2. Query Salesforce junction table (`Gong__Related_Account__c`) for Gong Call IDs
   - Leverages Gong-Salesforce integration
   - Returns list of call IDs already linked to the account
3. Batch fetch calls from Gong API using `/v2/calls/extensive`
   - Single API call with call IDs filter
   - Request AI content: `brief` (summary) and `keyPoints`
4. Extract and format Gong AI content for each call:
   - Metadata: title, date, duration, participants, URL
   - AI content: full brief, key points
5. Return structured summary (up to 10 most recent calls)

**Why This Approach is Faster**:
- Direct ID lookup vs. searching through all Gong calls
- Single batch API call vs. multiple individual queries
- No client-side filtering by account name or contacts
- Leverages existing Gong-Salesforce data sync

**Graceful Failure**:
```python
try:
    # Fetch call IDs from Salesforce
    call_ids = await salesforce.get_gong_call_ids(account_id)

    if call_ids:
        # Batch fetch from Gong
        gong_data = await gong.get_calls_by_ids(call_ids)
    else:
        gong_data = None
except Exception as e:
    logger.warning(f"Gong fetch failed: {e}")
    gong_data = None  # Continue without Gong
```

**Duration**: 1-3 seconds (faster than previous search approach)

**Why Optional**: System should work without Gong (not all orgs have it)

### Step 8: Slack History Fetching

**File**: `app/services/slack_history_fetcher.py`
**Class**: `SlackHistoryFetcher`

**When**: Only on stage changes (not new opportunities)

**What Happens**:
1. Fetch last 50 messages from Slack channel
2. Filter out bot messages (only human messages)
3. Extract text content
4. Return as context for AI analysis

**Why Important**: Maintains context continuity across stages
- Example: Rep mentioned "CFO concerned about pricing" in Stage 2
- Bot references this when suggesting next steps in Stage 3

**Duration**: 1-2 seconds

### Step 9: Load Sales Stage Guide

**File**: `services/sales_stage_extractor.py`
**Class**: `SalesStageExtractor`

**What Happens**:
1. Get the opportunity's current stage (e.g., "Qualification", "POC")
2. Load and parse `docs/professional_reference/sales_guide.md`
3. Map Salesforce stage name to guide section using mapping table
4. Extract the full stage section including:
   - Entry Conditions: What's needed to enter this stage
   - Exit Conditions: What's needed to exit/advance
   - Required Opportunity Fields: Must-have data for this stage
   - Red Flags: Warning signs to watch for
   - Next-Step Actions: Recommended actions
5. Return stage-specific text to pass to AI

**Example Extracted Content** (for "Qualification" stage):
```markdown
## Stage 2: Qualification

### Entry Conditions
- RSM call completed
- Champion hypothesis exists

### Exit Conditions
- Evaluation meeting scheduled

### Required Opportunity Fields
- Champion identified: Name and influence level
- Detailed pain & impact: Metrics/areas affected
- Decision roles: Who is involved

### Red Flags
- Champion unempowered or absent
- No measurable impact or metrics

### Next-Step Actions
- Run discovery to uncover metrics
- Prepare Evaluation meeting invite
```

**Stage Mapping**:
- Salesforce stages like "Discovery", "Qualification" → "Stage 2: Qualification"
- "POC", "Technical Validation" → "Stage 4: Technical Validation"
- Customizable in the markdown file (non-technical edits)

**Duration**: <50ms (file read + parse)

### Step 10: AI Message Generation

**File**: `app/services/update_message_builder.py`
**Class**: `UpdateMessageBuilder`

**What Happens**:
1. Build comprehensive context object:
   - Opportunity data (all 455 fields, MEDDIC scores, pain/value)
   - Gong AI content (full briefs, key points from calls)
   - Slack conversation history and recent discussion
   - **Sales stage guide** (entry/exit conditions, required fields, red flags)
   - Event type (created, stage_changed, etc.)
2. Call Gemini `gemini-2.0-flash` with system instruction + context + stage guide
3. Receive AI-generated insights in Slack mrkdwn format with stage-specific assessment
4. Build Slack Block Kit blocks:
   - Header with event emoji and opportunity name
   - Key metrics fields (stage, amount, close date, MEDDICC)
   - AI insights section
   - Next steps section
   - Links to Salesforce, close plans, etc.
5. **Fallback**: If AI fails, use basic template with raw data

**System Instruction**:
```
You are an expert sales assistant analyzing opportunity updates.

Generate a concise analysis covering:
1. Key Changes: What changed and why it matters
2. Deal Health: Current status and risks
3. Stage Assessment: Compare against stage requirements (entry/exit, required fields)
4. Red Flags: Missing fields, blockers, or concerns per stage guide
5. Next Steps: Specific actions based on stage requirements

Use *bold* (single asterisks) for Slack mrkdwn format.
Be specific, data-driven, and actionable.

[Stage guide is included in the system instruction with requirements for current stage]
```

**Context Sent to AI**:
```python
{
    'event_type': 'stage_changed',
    'opportunity': {
        'name': 'Acme Corp Deal',
        'stage': 'Discovery',
        'amount': 50000,
        'meddicc_score': 45,
        'customer_pain': 'Manual workflow bottlenecks',
        'why_torq': 'Automation platform',
        'potential_blockers': 'Budget approval',
        # ... all other fields
    },
    'gong': {
        'call_count': 3,
        'calls': [{
            'title': 'Discovery Call',
            'full_brief': 'Customer discussed budget constraints...',  # Gong AI
            'key_points': ['Budget: $50K', 'Timeline: Q2']
        }]
    },
    'slack_context': {
        'message_count': 12,
        'summary': 'Previously: CFO concerned about pricing...'
    }
}
```

**AI Output** (plain text, Slack mrkdwn):
```markdown
*Key Changes*
- Stage moved from Prospecting → Discovery
- MEDDICC score increased to 45/100

*Deal Health: YELLOW - Moderate Risk*
Budget not confirmed, decision process unclear.

*MEDDICC Assessment*
✅ Metrics: Strong ROI documented
⚠️ Economic Buyer: Not identified

*Recommended Next Steps*
1. Schedule call with CFO to validate budget
2. Request 30-day POC
```

**Duration**: 3-8 seconds (AI generation)

**Fallback Template** (if AI fails):
```python
blocks = [
    {"type": "header", "text": {"type": "plain_text", "text": f"📈 {opp_name}"}},
    {"type": "section", "fields": [
        {"type": "mrkdwn", "text": f"*Stage:*\n{stage}"},
        {"type": "mrkdwn", "text": f"*Amount:*\n${amount:,.0f}"}
    ]}
]
```

### Step 11: Post to Slack

**File**: `app/services/slack_sender.py`
**Class**: `SlackSender`

**What Happens**:
1. Post message to Slack channel using Block Kit
2. Include `@here` or `@channel` mention (configurable)
3. Store message in `slack_messages` table
   - `channel_id`, `message_ts` (timestamp), `content`, `created_at`
4. Log success/failure

**Block Kit Example**:
```python
blocks = [
    {
        "type": "header",
        "text": {"type": "plain_text", "text": "🎯 Opportunity Update"}
    },
    {
        "type": "section",
        "text": {"type": "mrkdwn", "text": "*Acme Corp - Enterprise Deal*"}
    },
    {
        "type": "section",
        "fields": [
            {"type": "mrkdwn", "text": "*Stage:*\nProspecting"},
            {"type": "mrkdwn", "text": "*Amount:*\n$50,000"}
        ]
    },
    {"type": "divider"},
    {
        "type": "section",
        "text": {"type": "mrkdwn", "text": "*Next Steps:*\n1. Research\n2. Outreach"}
    }
]
```

**Duration**: 1-2 seconds

### Step 12: Database Update

**What Happens**:
1. Update `webhook_events` table:
   - Set `status` = "completed" (or "failed")
   - Set `processed_at` timestamp
   - Store error message if failed
2. Insert `processing_logs` entries:
   - Each step logged (SF enrichment, Gong fetch, AI generation, etc.)
   - Duration, success/failure, error details
3. Commit transaction

**Why Important**: Debugging, metrics, replay capability

## Error Handling Strategy

### Critical Errors (Fail the Webhook)
- Salesforce API auth failure
- Slack API auth failure
- Database connection lost

**Action**: Mark event as "failed", alert admin, stop processing

### Non-Critical Errors (Continue Processing)
- Gong API unavailable
- AI generation failed
- Slack history fetch failed

**Action**: Log warning, use fallback, continue

### Retry Logic
- Salesforce API: Retry 3 times with exponential backoff
- Slack API: Built-in retry in SDK
- Gong API: Retry once, then skip

## Performance Targets

| Step | Target Duration | P95 Duration |
|------|----------------|--------------|
| Webhook receive | <100ms | 150ms |
| Database save | <50ms | 100ms |
| SF enrichment (if needed) | 1-2s | 3s |
| Slack channel create | 1-3s | 5s |
| Gong fetch | 2-5s | 8s |
| AI generation | 3-8s | 12s |
| Slack post | 1-2s | 3s |
| **Total** | **5-15s** | **25s** |

## Monitoring Points

### Key Metrics to Track
1. **Webhook receive rate** (events/hour)
2. **Processing success rate** (target: >95%)
3. **Average processing duration**
4. **AI fallback rate** (how often AI fails)
5. **Gong fetch success rate**

### Logging
- Each step logged with duration
- Correlation ID links all logs for one webhook
- JSON structured logs for easy parsing

**Example Log**:
```json
{
  "event_id": "evt_123",
  "step": "ai_generation",
  "duration_ms": 5234,
  "status": "success",
  "timestamp": "2026-02-10T12:34:56Z"
}
```

## Debugging Webhooks

### View Recent Webhooks
```bash
sqlite3 data/copilot.db "SELECT id, event_type, status, created_at FROM webhook_events ORDER BY created_at DESC LIMIT 10;"
```

### View Processing Logs for Event
```bash
sqlite3 data/copilot.db "SELECT step, status, duration_ms, error FROM processing_logs WHERE event_id = 'evt_123' ORDER BY created_at;"
```

### Replay Failed Webhook
(Future feature)
```python
# Re-process a failed webhook
await orchestrator.process_webhook(event_id="evt_123")
```

## Related Documentation

- [architecture.md](architecture.md) - System design overview
- [integrations.md](integrations.md) - External API details
- [getting-started.md](getting-started.md) - Local testing

---
Last updated: 2026-02-10

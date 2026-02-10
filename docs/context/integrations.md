# External Integrations

> Detailed guide to external API integrations: authentication, endpoints, error handling

## Integration Overview

| Service | Purpose | Auth Method | Required? | Graceful Failure? |
|---------|---------|-------------|-----------|-------------------|
| Salesforce | Source of truth for opportunities | OAuth 2.0 | ✅ Yes | ❌ Critical |
| Slack | Output destination | Bot Token | ✅ Yes | ❌ Critical |
| Google Gemini | AI-powered insights | API Key | ✅ Yes | ✅ Falls back to template |
| Gong | Call transcripts & summaries | Basic Auth | ⚠️ Optional | ✅ Continues without |
| Cognism | Contact enrichment | API Key | ⚠️ Optional | ✅ Continues without |
| DNS Tech Stack | Technology detection | API Key | ⚠️ Optional | ✅ Continues without |
| Outreach | Email sequence automation | API Key | ⚠️ Optional | ✅ Continues without |

## Salesforce Integration

### Purpose
- Source of truth for opportunity data
- Webhooks trigger bot actions
- Enrichment source for missing fields

### Authentication
**Method**: OAuth 2.0 (Username-Password Flow)

**Required Environment Variables**:
```bash
SALESFORCE_USERNAME=your-email@company.com
SALESFORCE_PASSWORD=your-password
SALESFORCE_SECURITY_TOKEN=your-token
SALESFORCE_CONSUMER_KEY=your-connected-app-key
SALESFORCE_CONSUMER_SECRET=your-connected-app-secret
SALESFORCE_SANDBOX=true  # or false for production
```

**Token Storage**: `.salesforce_tokens.json` (auto-created, not in git)

### API Endpoints Used

**1. Query API** - Fetch opportunity data
```python
# Query all fields for an opportunity
query = f"SELECT Id, Name, Amount, ... FROM Opportunity WHERE Id = '{opp_id}'"
result = sf.query(query)
```

**2. Describe API** - Get field metadata
```python
# Discover all available fields
metadata = sf.Opportunity.describe()
fields = [field['name'] for field in metadata['fields']]
```

**3. Related Objects** - Fetch contacts, history
```python
# Get contacts for opportunity
query = f"SELECT Id, Name, Email FROM OpportunityContactRole WHERE OpportunityId = '{opp_id}'"
contacts = sf.query(query)
```

### Rate Limits
- **Concurrent Requests**: 25 per org (shared across all users)
- **Daily API Calls**: 15,000 - 100,000 (depends on edition)
- **Mitigation**: Cache opportunity data, batch queries

### Error Handling
- **401 Unauthorized**: Token expired → Re-authenticate
- **400 Bad Request**: Invalid query → Log and alert
- **503 Service Unavailable**: SF downtime → Retry with backoff
- **INVALID_SESSION_ID**: Token refresh needed

**Implementation**: `services/salesforce.py`

### Webhook Configuration

**Trigger Events**:
- Opportunity Created (any stage)
- Opportunity Stage Changed
- (Optional) Any field updated

**Webhook URL**: `https://your-domain.com/webhooks/salesforce/opportunity`

**Payload Format**:
```json
{
  "event_type": "opportunity_created" | "opportunity_updated",
  "opportunity": {
    "Id": "006...",
    "Name": "Acme Corp - Enterprise Deal",
    "StageName": "Prospecting",
    "Amount": 50000,
    // ... up to 455 fields
  }
}
```

**Setup Instructions**: See `WEBHOOK_SETUP.md`

## Slack Integration

### Purpose
- Create dedicated channels per opportunity
- Post AI-generated context and insights
- Provide interface for rep/manager discussion

### Authentication
**Method**: Bot Token (OAuth 2.0)

**Required Environment Variables**:
```bash
SLACK_BOT_TOKEN=xoxb-your-bot-token
SLACK_APP_TOKEN=xapp-your-app-token  # (if using socket mode)
```

### Required Bot Scopes
```
channels:manage    # Create private channels
channels:read      # List channels
channels:write     # Set topics
chat:write         # Post messages
channels:history   # Read message history
users:read         # Get user info for invitations
```

### API Endpoints Used

**1. Create Channel** - `conversations.create`
```python
response = client.conversations_create(
    name=f"opp-{sanitized_name}",
    is_private=True
)
channel_id = response['channel']['id']
```

**2. Set Topic** - `conversations.setTopic`
```python
client.conversations_setTopic(
    channel=channel_id,
    topic=f"Amount: ${amount} | Stage: {stage}"
)
```

**3. Invite Users** - `conversations.invite`
```python
client.conversations_invite(
    channel=channel_id,
    users=[owner_id, manager_id]
)
```

**4. Post Message** - `chat.postMessage`
```python
client.chat_postMessage(
    channel=channel_id,
    blocks=[...],  # Slack Block Kit
    text="Fallback text for notifications"
)
```

**5. Fetch History** - `conversations.history`
```python
response = client.conversations_history(
    channel=channel_id,
    limit=50
)
messages = response['messages']
```

### Channel Naming Convention
- Format: `opp-{sanitized-opportunity-name}`
- Example: `opp-acme-corp-enterprise-deal`
- Rules: Lowercase, alphanumeric + hyphens, max 80 chars

### Channel Creation & Management

**Idempotency**: Check database first to prevent duplicate channels

**Error Handling**:
- **name_taken**: If channel name exists, look it up and reuse
- **not_in_channel**: Invite bot if removed
- **invalid_name**: Sanitize and retry

**User Invitation**:
- Invites opportunity owner by email lookup
- Handles nested Owner object from Salesforce enrichment
- Graceful failure if user not found in Slack workspace

### Slack Block Kit Messages
We use Block Kit for rich, structured messages.

**Example Structure**:
```json
{
  "blocks": [
    {"type": "header", "text": {"type": "plain_text", "text": "🎯 New Opportunity"}},
    {"type": "section", "text": {"type": "mrkdwn", "text": "*Acme Corp - Enterprise Deal*"}},
    {"type": "section", "fields": [
      {"type": "mrkdwn", "text": "*Amount:*\n$50,000"},
      {"type": "mrkdwn", "text": "*Stage:*\nProspecting"}
    ]},
    {"type": "divider"},
    {"type": "section", "text": {"type": "mrkdwn", "text": "*Next Steps:*\n1. Research\n2. Outreach"}}
  ]
}
```

### Rate Limits
- **Tier 1 Methods** (chat.postMessage): 1 request/second
- **Tier 2 Methods** (conversations.create): 20 requests/minute
- **Mitigation**: Built-in retry with exponential backoff

### Error Handling
- **channel_not_found**: Channel deleted → Recreate
- **not_in_channel**: Bot removed → Re-invite bot
- **rate_limited**: Retry after delay
- **invalid_auth**: Token expired → Alert admin

**Implementation**: `services/slack.py`

## Google Gemini Integration

### Purpose
- Analyze opportunity + Gong + Slack context
- Generate intelligent insights and recommendations
- Produce AI-powered deal health assessments
- Identify MEDDICC gaps and red flags

### Authentication
**Method**: API Key

**Required Environment Variables**:
```bash
GOOGLE_GEMINI_API_KEY=your-api-key
```

### Models Used
- **Smart Completion**: `gemini-2.0-flash` (complex reasoning, context analysis)
- **Fast Completion**: `gemini-1.5-flash` (quick summaries, simple extractions)
- **Context Window**: ~32k tokens
- **Output**: Plain text (Slack mrkdwn format)

### Smart Update Generation

**Process**:
1. Build comprehensive context from opportunity, Gong, and Slack data
2. Send to Gemini with structured prompt
3. Receive AI-generated insights in Slack mrkdwn format
4. Format into Slack Block Kit blocks
5. Fallback to basic template if AI fails

**Input Context Structure**:
```python
context = {
    'event_type': 'stage_changed',
    'opportunity': {
        'name': 'Acme Corp Deal',
        'stage': 'Discovery',
        'amount': 50000,
        'meddicc_score': 45,
        'customer_pain': 'Manual workflow bottlenecks',
        'why_torq': 'Automation platform',
        'potential_blockers': 'Budget approval',
        # ... all opportunity fields
    },
    'gong': {
        'call_count': 3,
        'calls': [
            {
                'title': 'Discovery Call',
                'date': '2024-01-15',
                'full_brief': 'Customer discussed...',  # Gong AI summary
                'key_points': ['Budget: $50K', 'Timeline: Q2']
            }
        ]
    },
    'slack_context': {
        'message_count': 12,
        'summary': 'Team discussed pricing concerns...'
    }
}
```

**System Instruction**:
```
You are an expert sales assistant analyzing opportunity updates.

Your task is to provide actionable insights based on:
- Current opportunity state and MEDDICC scores
- Recent Gong call data and customer conversations
- Previous Slack channel discussions
- Changes in opportunity fields

Generate a concise analysis covering:
1. Key Changes: What changed and why it matters
2. Deal Health: Current status and risks
3. MEDDICC Assessment: Gaps and strengths
4. Next Steps: 2-3 specific recommended actions
5. Red Flags: Any concerns or blockers

IMPORTANT: Use *bold* (single asterisks) for Slack mrkdwn format.
Be specific, data-driven, and actionable.
```

**Output Format** (plain text, Slack mrkdwn):
```markdown
*Key Changes*
- Stage moved from Prospecting → Discovery
- MEDDICC score increased to 45/100

*Deal Health: YELLOW - Moderate Risk*
Budget not confirmed, decision process unclear. Champion engaged but needs economic buyer access.

*MEDDICC Assessment*
✅ Metrics: Strong ROI documented
⚠️ Economic Buyer: Not identified
❌ Decision Criteria: Unknown

*Recommended Next Steps*
1. Schedule call with CFO to validate budget
2. Request 30-day POC to demonstrate value
3. Update Champion score after Friday meeting

*Red Flags*
- Close date is 2 weeks away but POC not started
- Competitor (WorkflowMax) mentioned in last call
```

### AI-Powered Features

**1. Context Continuity**
- Analyzes Slack channel history to maintain context across stage changes
- References previous discussions in new updates
- Example: "Previously: CFO concerned about pricing → Now: Schedule CFO call"

**2. Gong Call Integration**
- Receives full Gong AI summaries (brief + key points)
- Synthesizes insights from multiple calls
- Identifies trends and concerns

**3. MEDDICC Gap Analysis**
- Compares current scores against stage requirements
- Prioritizes gaps (critical, important, nice-to-have)
- Suggests specific actions to close gaps

### Rate Limits
- **Requests per minute**: 60 (varies by plan)
- **Requests per day**: Varies by plan
- **Timeout**: 90 seconds
- **Retry Strategy**: 3 attempts with exponential backoff

### Error Handling
- **API Error**: Fall back to basic message template
- **Timeout**: Retry once, then fallback
- **Quota Exceeded**: Alert admin, use fallback
- **Invalid Response**: Extract text, use as-is

**Fallback Template**:
```python
# Basic message if AI fails
blocks = [
    {"type": "header", "text": {"type": "plain_text", "text": f"📈 {opp_name}"}},
    {"type": "section", "fields": [
        {"type": "mrkdwn", "text": f"*Stage:*\n{stage}"},
        {"type": "mrkdwn", "text": f"*Amount:*\n${amount:,.0f}"}
    ]},
    {"type": "section", "text": {"type": "mrkdwn",
        "text": f"*MEDDICC Score:*\n{meddicc_score}/100"}}
]
```

**Implementation**: `services/gemini.py` (core AI service), `app/services/update_message_builder.py` (message generation)

## Gong Integration

### Purpose
- Fetch call transcripts and AI summaries
- Provide sales conversation context
- Extract MEDDIC signals (future)

### Authentication
**Method**: Basic Auth (Access Key + Secret)

**Required Environment Variables**:
```bash
GONG_BASE_URL=https://us-66463.api.gong.io
GONG_ACCESS_KEY=your-access-key
GONG_ACCESS_KEY_SECRET=your-access-key-secret
```

### Discovery Pattern: Salesforce-First Approach

**Optimization**: Instead of searching through all Gong calls, we fetch call IDs directly from Salesforce.

**How It Works**:
1. Get `AccountId` from opportunity
2. Query Salesforce junction table (`Gong__Related_Account__c`) for Gong Call IDs
3. Batch fetch calls from Gong by IDs using `/v2/calls/extensive`
4. Extract AI content (brief, key points)

**Why Faster**:
- Direct ID lookup vs. broad search
- Single batch API call vs. multiple queries
- Leverages Gong-Salesforce integration

**Salesforce Query**:
```python
# Query junction table for call IDs
SELECT
    Gong__Gong_Interaction__r.Gong__Call_ID__c,
    Gong__Gong_Interaction__r.Gong__Call_Start__c
FROM Gong__Related_Account__c
WHERE Gong__Related_Entity_ID__c = '{account_id}'
ORDER BY Gong__Gong_Interaction__r.Gong__Call_Start__c DESC
LIMIT 100
```

### API Endpoints Used

**1. Get Calls by IDs (Batch)** - `/v2/calls/extensive`
```python
POST /v2/calls/extensive
{
  "filter": {
    "callIds": ["123456789", "987654321"]
  },
  "contentSelector": {
    "exposedFields": {
      "parties": true,
      "metaData": true,
      "content": {
        "brief": true,        # Gong AI summary
        "keyPoints": true     # Gong AI key points
      }
    }
  }
}

Response: {
  "calls": [{
    "metaData": {
      "id": "123456789",
      "title": "Discovery Call",
      "started": "2024-01-15T10:00:00Z",
      "duration": 1800,
      "url": "https://..."
    },
    "parties": [...],
    "content": {
      "brief": "Customer discussed...",
      "keyPoints": [
        {"text": "Budget: $50K"},
        {"text": "Timeline: Q2"}
      ]
    }
  }]
}
```

**2. Search Calls (Fallback)** - `/v2/calls`
```python
# Used if Salesforce junction table query fails
POST /v2/calls
{
  "filter": {
    "callFromDate": "2024-01-01T00:00:00Z"
  }
}
```

### Rate Limits
- **Requests per day**: 5,000 (varies by plan)
- **Concurrent requests**: 10
- **Mitigation**: Salesforce-first approach reduces API calls significantly

### Error Handling
- **404 Not Found**: No calls found → Continue without Gong data
- **401 Unauthorized**: Invalid credentials → Alert admin, continue
- **429 Rate Limited**: Wait and retry, or skip if urgent
- **All Errors**: Log warning, continue processing (non-critical)

**Graceful Failure Strategy**:
```python
try:
    # Try Salesforce-first approach
    call_ids = await salesforce.get_gong_call_ids(account_id)
    gong_data = await gong_service.get_calls_by_ids(call_ids)
except Exception as e:
    logger.warning(f"Gong fetch failed: {e}")
    gong_data = None  # Continue without Gong
```

**Implementation**: `services/gong.py`, `services/salesforce.py`, `app/services/gong_summarizer.py`

## Additional Integrations

### Cognism (Contact Enrichment)
- **Purpose**: Enrich contact data with emails, phones, social profiles
- **Auth**: API Key
- **Status**: Optional, not yet integrated
- **Implementation**: `services/cognism.py`

### DNS Tech Stack (Technology Detection)
- **Purpose**: Detect technologies used by prospect
- **Auth**: API Key
- **Status**: Optional, proof-of-concept
- **Implementation**: `services/dns_tech_stack.py`

### Outreach (Email Sequences)
- **Purpose**: Trigger email sequences based on opportunity stage
- **Auth**: OAuth 2.0
- **Status**: Optional, planned for Phase 2
- **Implementation**: `services/outreach.py`

### Perplexity (Web Research)
- **Purpose**: Research prospects using web data
- **Auth**: API Key
- **Status**: Planned for Phase 2
- **Implementation**: `services/perplexity.py`

## Integration Testing

### Local Testing Strategy
1. **Salesforce**: Use sandbox environment
2. **Slack**: Create test workspace
3. **Gemini**: Use test API key (rate limits)
4. **Gong**: Use test account or mock responses

### Mock Responses (Future)
- Use `httpx-mock` for unit tests
- Create fixture files with example responses
- Test error conditions (rate limits, API errors)

## Monitoring Integration Health

### Metrics to Track
- API success rate per integration
- Average response time
- Error rate by type (auth, rate limit, timeout)
- Fallback trigger count (Gong, Gemini)

### Alerting
- Critical: Salesforce or Slack auth failure
- Warning: Gong unavailable for >1 hour
- Info: Gemini using fallback template

## Related Documentation

- [architecture.md](architecture.md) - How integrations fit into system design
- [webhook-flow.md](webhook-flow.md) - Detailed processing flow
- [getting-started.md](getting-started.md) - Setup API credentials

---
Last updated: 2026-02-10

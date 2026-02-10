# Webhook Receiver Setup Guide

This guide explains how to set up and use the AI Sales Copilot webhook receiver.

## Overview

The webhook receiver is a FastAPI application that:
1. Receives Salesforce opportunity webhooks  
2. Responds immediately (async processing)
3. Enriches data from Salesforce if needed
4. Auto-creates Slack channels for opportunities
5. Fetches Gong call summaries (graceful failure)
6. Generates AI-powered update messages
7. Posts to Slack

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 3. Run server
uvicorn app.main:app --reload --port 8000

# 4. Test webhook
curl -X POST http://localhost:8000/webhooks/salesforce/opportunity \
  -H "Content-Type: application/json" \
  -d '{"event_type":"opportunity_created","opportunity":{"Id":"TEST001","Name":"Test Opp","StageName":"Prospecting"}}'
```

## Supported Webhook Events

- **opportunity_created** - New opportunity created in any stage
- **stage_changed** - Opportunity moved to different stage
- **field_updated** - Any field updated on opportunity

## Field Support

The webhook receiver supports all **455 Salesforce Opportunity fields**:
- **35 standard fields** (Id, Name, Amount, Stage, etc.)
- **420 custom fields** (MEDDICC scores, POC fields, ARR fields, etc.)

See `closer-bot-docs/salesforce-opp-fields.md` for complete field list.

## How It Works

### 1. Webhook Receipt
```
Salesforce → FastAPI (/webhooks/salesforce/opportunity)
           ← 200 OK (immediate response)
```

### 2. Background Processing
```
1. Parse webhook payload
2. Check if we need more data from Salesforce
3. Get or create Slack channel for opportunity
4. Fetch Gong call summaries (optional, graceful failure)
5. Fetch Slack channel message history
6. Generate AI-powered update with Gemini
7. Post to Slack channel
8. Record in database
```

### 3. Slack Channel Auto-Creation

For each new opportunity, the system:
- Creates channel named: `opp-{sanitized-opportunity-name}`
- Sets topic with key metrics (Stage, Amount, Close Date)
- Posts welcome message
- Stores mapping in database

### 4. AI Message Generation

Uses Google Gemini to analyze:
- Opportunity data (all 455 fields)
- Gong call summaries and insights  
- Previous Slack channel discussion
- MEDDICC scores and qualification

Generates intelligent updates with:
- Key metrics and changes
- Insights and recommendations
- Next steps
- Risk assessment

## API Endpoints

### POST /webhooks/salesforce/opportunity
Receive Salesforce webhook

**Request:**
```json
{
  "event_type": "stage_changed",
  "opportunity": {
    "Id": "006xxx",
    "Name": "Acme Corp Deal",
    "StageName": "Qualification",
    "Amount": 75000,
    // ... all other fields
  }
}
```

**Response:**
```json
{
  "status": "accepted",
  "webhook_event_id": 123,
  "opportunity_id": "006xxx",
  "message": "Webhook received and queued for processing"
}
```

### GET /webhooks/salesforce/events
List webhook events

Query params: `limit`, `offset`, `processed`

### GET /webhooks/salesforce/events/{id}
Get webhook event details

### GET /health
Health check

## Database Schema

**OpportunityChannelMapping** - Maps opportunities to Slack channels  
**WebhookEvent** - Audit log of all webhooks  
**ProcessingLog** - Detailed step-by-step processing logs  
**SlackMessage** - Record of sent Slack messages

## Configuration

All configuration via `.env` file:

```bash
# Required
SALESFORCE_USERNAME=...
SALESFORCE_PASSWORD=...
SALESFORCE_SECURITY_TOKEN=...
SLACK_BOT_TOKEN=...
GEMINI_API_KEY=...

# Optional
GONG_API_KEY=...  # Optional, graceful failure
ENABLE_GONG=true
AUTO_CREATE_SLACK_CHANNELS=true
```

## Deployment

### Development
```bash
uvicorn app.main:app --reload --port 8000
```

### Production
```bash
# Option 1: Docker
docker build -t ai-sales-copilot .
docker run -d -p 8000:8000 --env-file .env ai-sales-copilot

# Option 2: Direct
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Monitoring

### View Logs
```bash
# Check processing for specific opportunity
grep "006Jy00000fxI2vIAE" logs/app.log

# Find errors
grep ERROR logs/app.log
```

### Query Database
```bash
sqlite3 data/copilot.db

# Recent webhooks
SELECT * FROM webhook_events ORDER BY received_at DESC LIMIT 10;

# Processing logs for webhook
SELECT * FROM processing_logs WHERE webhook_event_id = 123 ORDER BY timestamp;

# Channel mappings
SELECT * FROM opportunity_channel_mappings;
```

### API Monitoring
```bash
# List recent events
curl http://localhost:8000/webhooks/salesforce/events

# Get event details
curl http://localhost:8000/webhooks/salesforce/events/123
```

## Troubleshooting

**Webhook not received?**
- Check Salesforce outbound message queue
- Verify endpoint URL is accessible
- Check firewall/network settings

**Messages not in Slack?**
- Verify Slack bot permissions: `channels:manage`, `chat:write`
- Check processing logs in database
- Review application logs

**No Gong data?**
- Gong failures are graceful - messages still sent
- Verify Gong API credentials
- Check `ENABLE_GONG=true` in .env

**AI generation failing?**
- System falls back to basic message
- Verify Gemini API key
- Check API quotas/limits

## Next Steps

1. ✅ **Webhook receiver created** - FastAPI app ready
2. ⏳ **Configure Salesforce webhook** - Set up outbound message
3. ⏳ **Configure Slack app** - Create bot with permissions  
4. ⏳ **Set up Gemini API** - Get API key
5. ⏳ **Optional: Configure Gong** - Get API credentials
6. ⏳ **Deploy** - Run in production environment

## Support

For detailed implementation docs, see the service files in `app/services/`:
- `webhook_orchestrator.py` - Main processing logic
- `slack_channel_manager.py` - Slack channel creation
- `salesforce_enricher.py` - SF data enrichment
- `gong_summarizer.py` - Gong integration
- `update_message_builder.py` - AI message generation
- `slack_sender.py` - Slack message posting

# Getting Started

> Setup instructions, local development workflow, and common tasks

## Prerequisites

### Required
- **Python 3.10+** - Check: `python --version`
- **pip** - Package installer (comes with Python)
- **Git** - Version control
- **Salesforce Developer Account** - For sandbox testing
- **Slack Workspace** - For testing bot

### Recommended
- **PyCharm or VSCode** - IDE with Python support
- **Postman or curl** - For testing webhooks
- **SQLite browser** - For inspecting database (DB Browser for SQLite)

## Initial Setup

### 1. Clone and Navigate
```bash
cd /Users/omersella/PycharmProjects/ai-sales-copilot
```

### 2. Create Virtual Environment
```bash
# Create virtual environment
python3 -m venv .venv

# Activate (macOS/Linux)
source .venv/bin/activate

# Activate (Windows)
.venv\Scripts\activate

# Verify activation (should show .venv in prompt)
which python  # Should point to .venv/bin/python
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt

# Verify installation
pip list | grep fastapi  # Should show fastapi==0.109.0
```

### 4. Configure Environment Variables

Copy the example environment file:
```bash
cp .env.example .env
```

Edit `.env` with your API credentials:
```bash
# Salesforce (Required)
SALESFORCE_USERNAME=your-email@company.com
SALESFORCE_PASSWORD=your-password
SALESFORCE_SECURITY_TOKEN=your-token
SALESFORCE_CONSUMER_KEY=your-connected-app-key
SALESFORCE_CONSUMER_SECRET=your-connected-app-secret
SALESFORCE_SANDBOX=true  # Set to false for production

# Slack (Required)
SLACK_BOT_TOKEN=xoxb-your-bot-token
SLACK_APP_TOKEN=xapp-your-app-token  # Optional, for socket mode

# Google Gemini (Required)
GOOGLE_GEMINI_API_KEY=your-gemini-api-key

# Gong (Optional - system works without it)
GONG_BASE_URL=https://us-66463.api.gong.io
GONG_ACCESS_KEY=your-access-key
GONG_ACCESS_KEY_SECRET=your-secret

# Cognism (Optional)
COGNISM_API_KEY=your-api-key

# DNS Tech Stack (Optional)
DNS_API_KEY=your-api-key
```

**How to Get API Keys**: See [integrations.md](integrations.md) for setup instructions

### 5. Initialize Database

The database is auto-created on first run, but you can initialize manually:

```bash
# Database will be created at: data/copilot.db
mkdir -p data

# Run the app once to create tables
python -c "from app.database import init_db; init_db()"
```

## Running Locally

### Start the Server
```bash
# Activate virtual environment if not already active
source .venv/bin/activate

# Start server with auto-reload (development mode)
uvicorn app.main:app --reload --port 8000

# Alternative: Run with custom host/port
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

**Expected Output**:
```
INFO:     Will watch for changes in these directories: ['/Users/omersella/PycharmProjects/ai-sales-copilot']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Verify Server is Running
```bash
# Test health check endpoint
curl http://localhost:8000/health

# Expected response:
{"status": "healthy", "timestamp": "2026-02-10T12:34:56Z"}
```

### View API Documentation
Open in browser: http://localhost:8000/docs

FastAPI auto-generates interactive API docs (Swagger UI)

## Testing Webhooks Locally

### Problem: Salesforce Can't Reach Localhost

Salesforce webhooks need a public URL. Use a tunneling service:

### Option 1: ngrok (Recommended)
```bash
# Install ngrok (macOS)
brew install ngrok/ngrok/ngrok

# Authenticate (sign up at ngrok.com for free account)
ngrok config add-authtoken YOUR_NGROK_TOKEN

# Start tunnel
ngrok http 8000

# Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
# This is your webhook URL
```

**Webhook URL**: `https://abc123.ngrok.io/webhooks/salesforce/opportunity`

### Option 2: localtunnel
```bash
# Install (requires Node.js)
npm install -g localtunnel

# Start tunnel
lt --port 8000

# Copy the URL (e.g., https://xyz.loca.lt)
```

**Webhook URL**: `https://xyz.loca.lt/webhooks/salesforce/opportunity`

### Configure Salesforce Webhook

See `WEBHOOK_SETUP.md` for detailed instructions.

**Quick Summary**:
1. Go to Salesforce Setup → Process Builder or Flow
2. Create new process: "Opportunity Update Trigger"
3. Add action: "Send Outbound Message"
4. Endpoint URL: `https://your-tunnel.ngrok.io/webhooks/salesforce/opportunity`
5. Include fields: All opportunity fields (or at minimum: Id, Name, StageName, Amount)

### Test with curl

Send a test webhook manually:
```bash
curl -X POST http://localhost:8000/webhooks/salesforce/opportunity \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "opportunity_created",
    "opportunity": {
      "Id": "006TEST001",
      "Name": "Test Opportunity - Acme Corp",
      "StageName": "Prospecting",
      "Amount": 50000,
      "OwnerId": "005USER001",
      "AccountId": "001ACCOUNT001"
    }
  }'
```

**Expected Response**:
```json
{
  "status": "accepted",
  "event_id": "evt_123abc"
}
```

### Check Processing
```bash
# View recent webhook events
sqlite3 data/copilot.db "SELECT id, event_type, status, created_at FROM webhook_events ORDER BY created_at DESC LIMIT 5;"

# View processing logs
sqlite3 data/copilot.db "SELECT step, status, duration_ms FROM processing_logs WHERE event_id = 'evt_123abc';"
```

## Development Workflow

### Making Code Changes

1. **Edit files** in your IDE
2. **Server auto-reloads** (if using `--reload` flag)
3. **Test changes** with curl or Postman
4. **Check logs** in terminal for errors

### Running Scripts

**Discover Salesforce Fields**:
```bash
source .venv/bin/activate
python scripts/discover_opportunity_fields.py
```

This script lists all available Salesforce Opportunity fields.

### Database Management

**View tables**:
```bash
sqlite3 data/copilot.db ".tables"
# Output: opportunity_channel_mappings  processing_logs  slack_messages  webhook_events
```

**View schema**:
```bash
sqlite3 data/copilot.db ".schema webhook_events"
```

**Query data**:
```bash
# View recent webhooks
sqlite3 data/copilot.db "SELECT * FROM webhook_events ORDER BY created_at DESC LIMIT 10;"

# View channel mappings
sqlite3 data/copilot.db "SELECT * FROM opportunity_channel_mappings;"

# View Slack messages
sqlite3 data/copilot.db "SELECT channel_id, content, created_at FROM slack_messages ORDER BY created_at DESC LIMIT 5;"
```

**Reset database** (start fresh):
```bash
rm data/copilot.db
# Will be recreated on next server start
```

### Logs

**Server logs**: Printed to terminal (stdout)

**Log files** (if configured):
- `server.log` - Application logs
- `ngrok.log` - ngrok tunnel logs
- `localtunnel.log` - localtunnel logs

**Viewing logs**:
```bash
# Follow server logs
tail -f server.log

# Search for errors
grep ERROR server.log
```

## Common Development Tasks

### Test Salesforce Integration
```bash
source .venv/bin/activate
python -c "
from services.salesforce import SalesforceService
from config import config

sf = SalesforceService(
    username=config.SALESFORCE_USERNAME,
    password=config.SALESFORCE_PASSWORD,
    security_token=config.SALESFORCE_SECURITY_TOKEN,
    sandbox=config.SALESFORCE_SANDBOX
)

# Test query
result = sf.query('SELECT Id, Name FROM Opportunity LIMIT 5')
print(result)
"
```

### Test Slack Integration
```bash
source .venv/bin/activate
python -c "
from services.slack import SlackService
from config import config

slack = SlackService(bot_token=config.SLACK_BOT_TOKEN)

# Test channel creation
channel = slack.create_channel('test-channel-001')
print(f'Created channel: {channel}')
"
```

### Test Gemini AI
```bash
source .venv/bin/activate
python -c "
from services.gemini import GeminiService
from config import config

gemini = GeminiService(api_key=config.GOOGLE_GEMINI_API_KEY)

# Test generation
result = gemini.generate('Summarize this opportunity: Acme Corp, $50K, Stage: Prospecting')
print(result)
"
```

## Troubleshooting

### Server Won't Start

**Error**: `ModuleNotFoundError: No module named 'fastapi'`
- **Fix**: Activate virtual environment and install dependencies
  ```bash
  source .venv/bin/activate
  pip install -r requirements.txt
  ```

**Error**: `Address already in use`
- **Fix**: Kill process on port 8000
  ```bash
  lsof -ti:8000 | xargs kill -9
  # Or use a different port
  uvicorn app.main:app --reload --port 8001
  ```

### Salesforce Connection Issues

**Error**: `Invalid username, password, security token; or user locked out`
- **Fix**: Verify credentials in `.env`
- Reset security token in Salesforce (Setup → Personal Information → Reset Security Token)
- Check if using sandbox (set `SALESFORCE_SANDBOX=true`)

**Error**: `SSL: CERTIFICATE_VERIFY_FAILED`
- **Fix**: Update Python certificates
  ```bash
  pip install --upgrade certifi
  ```

### Slack API Errors

**Error**: `not_authed` or `invalid_auth`
- **Fix**: Verify `SLACK_BOT_TOKEN` in `.env` starts with `xoxb-`
- Reinstall Slack app to workspace

**Error**: `missing_scope`
- **Fix**: Add required scopes in Slack App settings (see [integrations.md](integrations.md))

### Database Issues

**Error**: `no such table: webhook_events`
- **Fix**: Initialize database
  ```bash
  rm data/copilot.db  # Remove old DB if exists
  python -c "from app.database import init_db; init_db()"
  ```

**Error**: `database is locked`
- **Fix**: Close any open SQLite connections (DB Browser, other terminals)

### Webhook Not Triggering

**Checklist**:
1. ✅ Server running? `curl http://localhost:8000/health`
2. ✅ Tunnel active? Visit ngrok URL in browser
3. ✅ Salesforce webhook configured with correct URL?
4. ✅ Opportunity changed in Salesforce?
5. ✅ Check Salesforce Setup → Monitoring → Outbound Messages

## IDE Setup

### PyCharm
1. **Open project**: File → Open → Select project directory
2. **Configure interpreter**: PyCharm Settings → Project → Python Interpreter → Add → Existing Environment → Select `.venv/bin/python`
3. **Run configuration**:
   - Script path: `/path/to/.venv/bin/uvicorn`
   - Parameters: `app.main:app --reload --port 8000`
   - Working directory: Project root

### VSCode
1. **Open project**: File → Open Folder → Select project directory
2. **Select interpreter**: Cmd+Shift+P → "Python: Select Interpreter" → Select `.venv/bin/python`
3. **Install Python extension**: Microsoft Python extension
4. **Run configuration** (`.vscode/launch.json`):
   ```json
   {
     "version": "0.2.0",
     "configurations": [
       {
         "name": "FastAPI",
         "type": "python",
         "request": "launch",
         "module": "uvicorn",
         "args": ["app.main:app", "--reload", "--port", "8000"],
         "jinja": true
       }
     ]
   }
   ```

## Next Steps

Once your local environment is running:

1. **Test webhook flow**: Send test webhook, verify Slack message
2. **Explore integrations**: Test Salesforce, Gong, Gemini individually
3. **Read codebase**: Start with `app/main.py`, then `app/services/webhook_orchestrator.py`
4. **Make changes**: Add features, fix bugs, experiment
5. **Review docs**: [architecture.md](architecture.md), [webhook-flow.md](webhook-flow.md)

## Related Documentation

- [integrations.md](integrations.md) - How to get API keys
- [webhook-flow.md](webhook-flow.md) - Understanding the processing flow
- [coding-conventions.md](coding-conventions.md) - Code style guide
- [deployment.md](deployment.md) - Production deployment

---
Last updated: 2026-02-10

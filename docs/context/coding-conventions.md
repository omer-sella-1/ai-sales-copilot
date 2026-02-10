# Coding Conventions

> Code style, patterns, and best practices for the AI Sales Copilot project

## General Philosophy

1. **Readability over cleverness** - Code is read more than written
2. **Explicit is better than implicit** - Clear code beats concise code
3. **Fail fast and loudly** - Don't hide errors, surface them
4. **Async by default** - Use `async/await` for I/O operations
5. **Type hints everywhere** - Help IDEs and catch errors early

## Python Style Guide

### PEP 8 Compliance

We follow [PEP 8](https://peps.python.org/pep-0008/) with these tools:

- **black** - Auto-formatter (opinionated, no config)
- **isort** - Import sorting
- **flake8** - Linting (PEP 8 checks)
- **mypy** - Static type checking

**Run before committing**:
```bash
# Format code
black .

# Sort imports
isort .

# Check style
flake8 app/ services/

# Type check
mypy app/ services/
```

### Line Length
- **Max 88 characters** (black default)
- Exception: Long strings (URLs, error messages)

### Indentation
- **4 spaces** (never tabs)
- Continuation lines: Align with opening delimiter or use hanging indent

### Imports

**Order** (enforced by isort):
1. Standard library imports
2. Third-party imports
3. Local application imports

**Format**:
```python
# Standard library
import os
from datetime import datetime
from typing import Optional, Dict, List

# Third-party
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx

# Local
from app.database import get_db, WebhookEvent
from services.salesforce import SalesforceService
from config import config
```

**Absolute imports only** (no relative imports):
```python
# ✅ Good
from app.services.webhook_orchestrator import WebhookOrchestrator
from services.salesforce import SalesforceService

# ❌ Bad
from ..services import webhook_orchestrator
from . import database
```

## Naming Conventions

### Files and Directories
- `snake_case.py` for Python files
- `kebab-case.md` for documentation
- `lowercase` for package directories (no underscores)

**Examples**:
- ✅ `webhook_orchestrator.py`, `salesforce.py`
- ✅ `getting-started.md`, `webhook-flow.md`
- ❌ `WebhookOrchestrator.py`, `SalesForce.py`

### Variables and Functions
- `snake_case` for variables and functions
- Descriptive names (avoid abbreviations)

**Examples**:
```python
# ✅ Good
opportunity_id = "006..."
def fetch_opportunity_data(opp_id: str):
    ...

# ❌ Bad
oppId = "006..."  # camelCase
def fetch_opp_data(id):  # Ambiguous, no type hint
    ...
```

### Classes
- `PascalCase` for class names
- Noun phrases (describes what the class *is*)

**Examples**:
```python
# ✅ Good
class WebhookOrchestrator:
    ...

class SalesforceService:
    ...

# ❌ Bad
class webhook_orchestrator:  # snake_case
    ...

class Process_Webhook:  # Verb, underscores
    ...
```

### Constants
- `UPPER_SNAKE_CASE` for constants
- Define at module level

**Examples**:
```python
# ✅ Good
MAX_RETRIES = 3
SALESFORCE_BASE_URL = "https://login.salesforce.com"
DEFAULT_TIMEOUT_SECONDS = 30

# ❌ Bad
maxRetries = 3  # camelCase
salesforce_base_url = "..."  # lowercase
```

### Private Members
- Prefix with single underscore `_` for internal use
- Not enforced, but signals intent

**Examples**:
```python
class SalesforceService:
    def __init__(self, username: str):
        self._username = username  # Internal
        self._access_token: Optional[str] = None  # Internal

    def _refresh_token(self):  # Internal method
        ...

    def query(self, soql: str):  # Public method
        ...
```

## Type Hints

**Always use type hints** for function signatures and class attributes.

### Function Signatures
```python
from typing import Optional, List, Dict

def fetch_opportunity(
    opp_id: str,
    include_contacts: bool = False
) -> Dict[str, any]:
    ...

async def process_webhook(
    event_id: str,
    db: Session
) -> Optional[str]:
    ...
```

### Class Attributes
```python
from typing import Optional

class WebhookEvent:
    id: str
    event_type: str
    payload: Dict[str, any]
    status: str
    error_message: Optional[str] = None
    created_at: datetime
```

### Return Types
- Use `-> None` for functions that don't return a value
- Use `-> Optional[T]` for nullable returns
- Use `-> List[T]`, `-> Dict[K, V]` for collections

### Type Aliases (for complex types)
```python
from typing import Dict, List

# Type alias for readability
OpportunityData = Dict[str, any]
GongCallList = List[Dict[str, any]]

def analyze_calls(calls: GongCallList) -> OpportunityData:
    ...
```

## Async/Await Patterns

### When to Use Async
- ✅ External API calls (Salesforce, Gong, Slack)
- ✅ Database queries (with async drivers)
- ✅ File I/O (if using aiofiles)
- ❌ CPU-bound computations
- ❌ Simple in-memory operations

### Async Function Definition
```python
# ✅ Good - Async for I/O
async def fetch_from_api(url: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        return response.json()

# ✅ Good - Sync for computation
def calculate_score(data: dict) -> float:
    return sum(data.values()) / len(data)

# ❌ Bad - Unnecessary async
async def add_numbers(a: int, b: int) -> int:
    return a + b  # No I/O, doesn't need async
```

### Awaiting Multiple Operations

**Parallel** (no dependencies):
```python
import asyncio

# ✅ Good - Run in parallel
sf_data, gong_data = await asyncio.gather(
    fetch_salesforce_data(opp_id),
    fetch_gong_summaries(account_name)
)
```

**Sequential** (has dependencies):
```python
# ✅ Good - Sequential when needed
channel_id = await create_slack_channel(opp_name)
await post_message_to_slack(channel_id, message)
```

## Error Handling

### Exceptions

**Use specific exceptions**:
```python
# ✅ Good
try:
    response = await client.get(url)
    response.raise_for_status()
except httpx.HTTPStatusError as e:
    logger.error(f"HTTP error: {e.response.status_code}")
    raise
except httpx.RequestError as e:
    logger.error(f"Request failed: {e}")
    raise

# ❌ Bad
try:
    response = await client.get(url)
except Exception as e:  # Too broad
    pass  # Silently swallowing errors
```

### Graceful Failure (Optional Services)

For non-critical services (Gong, Cognism):
```python
# ✅ Good - Graceful failure
try:
    gong_data = await fetch_gong_summaries(account_name)
except GongAPIError as e:
    logger.warning(f"Gong unavailable: {e}")
    gong_data = None  # Continue without Gong

# Continue processing with gong_data = None
```

### Logging Errors

Always log errors with context:
```python
import logging

logger = logging.getLogger(__name__)

try:
    result = await process_webhook(event_id)
except Exception as e:
    logger.error(
        f"Webhook processing failed",
        extra={
            "event_id": event_id,
            "error_type": type(e).__name__,
            "error_message": str(e)
        },
        exc_info=True  # Include stack trace
    )
    raise
```

## Logging

### Logger Setup
```python
import logging

logger = logging.getLogger(__name__)  # Use module name
```

### Log Levels
- **DEBUG**: Detailed information for debugging
- **INFO**: General informational messages
- **WARNING**: Non-critical issues (graceful failures)
- **ERROR**: Critical errors that prevent operation
- **CRITICAL**: System-level failures

### Log Format
```python
# ✅ Good - Structured, informative
logger.info(
    f"Webhook received: {event_type}",
    extra={"event_id": event_id, "opp_id": opp_id}
)

logger.warning(
    f"Gong API unavailable, continuing without call data",
    extra={"account_name": account_name}
)

logger.error(
    f"Slack message posting failed",
    extra={"channel_id": channel_id, "error": str(e)},
    exc_info=True
)

# ❌ Bad - Uninformative
logger.info("Processing")  # What are we processing?
logger.error("Error")  # What error?
```

## Database Patterns

### Model Definition (SQLAlchemy)
```python
from sqlalchemy import Column, String, DateTime, Text
from app.database import Base

class WebhookEvent(Base):
    __tablename__ = "webhook_events"

    id = Column(String, primary_key=True)
    event_type = Column(String, nullable=False)
    payload = Column(Text, nullable=False)  # JSON as text
    status = Column(String, nullable=False, default="pending")
    created_at = Column(DateTime, nullable=False)
```

### Database Sessions

Use dependency injection (FastAPI):
```python
from fastapi import Depends
from app.database import get_db

@router.post("/endpoint")
async def handler(db: Session = Depends(get_db)):
    # Use db session
    event = WebhookEvent(...)
    db.add(event)
    db.commit()
    return {"status": "success"}
```

**Don't forget to commit**:
```python
# ✅ Good
db.add(event)
db.commit()
db.refresh(event)  # If you need updated data

# ❌ Bad
db.add(event)  # Forgot to commit
```

## Pydantic Models

### Model Definition
```python
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class OpportunityWebhook(BaseModel):
    event_type: str = Field(..., description="Type of event")
    opportunity: OpportunityData

    class Config:
        # Allow extra fields (forward compatibility)
        extra = "allow"
```

### Field Validation
```python
from pydantic import BaseModel, validator

class Opportunity(BaseModel):
    amount: float
    stage_name: str

    @validator("amount")
    def amount_must_be_positive(cls, v):
        if v < 0:
            raise ValueError("Amount must be positive")
        return v
```

## Testing Conventions (Future)

### Test File Naming
- `test_module_name.py` for testing `module_name.py`
- Place in `tests/` directory

### Test Function Naming
- `test_<function_name>_<scenario>`

**Examples**:
```python
def test_fetch_opportunity_success():
    ...

def test_fetch_opportunity_not_found():
    ...

def test_process_webhook_with_missing_fields():
    ...
```

### Async Tests
```python
import pytest

@pytest.mark.asyncio
async def test_async_function():
    result = await my_async_function()
    assert result == expected
```

## Comments and Docstrings

### Docstrings (Required for Public Functions/Classes)

Use Google-style docstrings:
```python
def fetch_opportunity(opp_id: str, include_history: bool = False) -> dict:
    """
    Fetch opportunity data from Salesforce.

    Args:
        opp_id: Salesforce Opportunity ID (e.g., "006...")
        include_history: Whether to include field history

    Returns:
        Dictionary containing opportunity data

    Raises:
        SalesforceAPIError: If API call fails
        ValueError: If opp_id is invalid format
    """
    ...
```

### Inline Comments

Use sparingly - code should be self-explanatory.

```python
# ✅ Good - Explains non-obvious logic
# Use exponential backoff to avoid rate limits
await asyncio.sleep(2 ** retry_count)

# ❌ Bad - Restates code
# Increment i by 1
i += 1
```

### TODOs

Format: `# TODO(username): Description`
```python
# TODO(omer): Implement retry logic with exponential backoff
# TODO(team): Replace with Celery queue in Phase 2
```

## File Structure

### Module Organization
```python
"""
Module docstring: Brief description of what this module does.
"""

# Imports (grouped by isort)
import os
from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel

from app.database import get_db
from services.salesforce import SalesforceService

# Constants
MAX_RETRIES = 3
TIMEOUT_SECONDS = 30

# Type aliases
OpportunityData = Dict[str, any]

# Classes
class MyService:
    ...

# Functions
def helper_function():
    ...

# Main execution (if script)
if __name__ == "__main__":
    ...
```

## FastAPI Patterns

### Router Organization
```python
from fastapi import APIRouter, HTTPException, BackgroundTasks

router = APIRouter(prefix="/webhooks/salesforce", tags=["webhooks"])

@router.post("/opportunity")
async def receive_webhook(
    payload: dict,
    background_tasks: BackgroundTasks
):
    # Validate
    if not payload.get("opportunity"):
        raise HTTPException(status_code=422, detail="Missing opportunity")

    # Process (async background)
    background_tasks.add_task(process_webhook, payload)

    return {"status": "accepted"}
```

### Error Responses
```python
from fastapi import HTTPException

# ✅ Good - Informative error
raise HTTPException(
    status_code=422,
    detail="Missing required field: opportunity.Id"
)

# ❌ Bad - Vague error
raise HTTPException(status_code=400, detail="Bad request")
```

## Security Best Practices

1. **Never commit secrets**: Use `.env` for credentials
2. **Validate all inputs**: Use Pydantic models
3. **Sanitize data**: Escape user input before displaying
4. **Use HTTPS**: Always in production
5. **Rate limiting**: Implement for public endpoints (Phase 2)

## Performance Tips

1. **Use connection pooling**: httpx.AsyncClient() with context manager
2. **Batch database operations**: Insert multiple rows at once
3. **Cache expensive calls**: Redis for Salesforce/Gong data (Phase 2)
4. **Limit query results**: Always use LIMIT in SOQL queries
5. **Profile bottlenecks**: Use `asyncio` timing, not guesswork

## Code Review Checklist

Before submitting code:

- [ ] Code formatted with `black`
- [ ] Imports sorted with `isort`
- [ ] No `flake8` errors
- [ ] Type hints on all functions
- [ ] Docstrings on public functions
- [ ] Errors logged with context
- [ ] No secrets in code
- [ ] Tests pass (when we have them)
- [ ] Documentation updated (if needed)

## Related Documentation

- [project-structure.md](project-structure.md) - Where to put files
- [getting-started.md](getting-started.md) - Development workflow
- [architecture.md](architecture.md) - System design patterns

---
Last updated: 2026-02-10

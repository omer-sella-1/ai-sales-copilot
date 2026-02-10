"""
Salesforce Webhook Router
Receives webhooks from Salesforce and triggers background processing
"""
import logging
from typing import Dict, Any
from fastapi import APIRouter, BackgroundTasks, Request, HTTPException, Depends
from sqlalchemy.orm import Session

from app.models.salesforce import SalesforceWebhookPayload
from app.database import get_db, WebhookEvent
from app.services.webhook_orchestrator import WebhookOrchestrator

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/opportunity")
async def receive_opportunity_webhook(
    payload: Dict[str, Any],
    background_tasks: BackgroundTasks,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Receive Salesforce Opportunity webhook

    Supports:
    - Opportunity Created (any stage)
    - Opportunity Stage Changed
    - Opportunity Field Updated

    Responds immediately (200 OK) and processes in background
    """
    try:
        # Log the raw payload to see what Salesforce is actually sending
        logger.info(f"Raw webhook payload: {payload}")
        logger.info(f"Received Salesforce webhook: {payload.get('event_type', 'unknown')}")

        # Extract opportunity ID from various possible formats
        opportunity_id = None

        # Format 1: Full payload with opportunity object
        if payload.get('opportunity') and isinstance(payload['opportunity'], dict):
            opportunity_id = payload['opportunity'].get('Id')

        # Format 2: Just opportunity ID (Salesforce Platform Event style)
        elif payload.get('opportunityId'):
            opportunity_id = payload['opportunityId']
            # Reconstruct expected format for backward compatibility
            payload = {
                'event_type': 'opportunity_updated',
                'opportunity': {
                    'Id': opportunity_id
                }
            }
            logger.info(f"Reconstructed payload for opportunity ID: {opportunity_id}")

        # Format 3: Direct Id field
        elif payload.get('Id'):
            opportunity_id = payload['Id']
            payload = {
                'event_type': 'opportunity_updated',
                'opportunity': {
                    'Id': opportunity_id
                }
            }

        if not opportunity_id:
            raise HTTPException(
                status_code=400,
                detail="Could not find opportunity ID in payload. Expected 'opportunity.Id', 'opportunityId', or 'Id'"
            )

        # Parse and validate with Pydantic
        try:
            validated_payload = SalesforceWebhookPayload(**payload)
        except Exception as e:
            logger.warning(f"Payload validation warning: {e}")
            # Continue even if validation has warnings (extra fields are OK)
            validated_payload = None

        # Store webhook event in database
        webhook_event = WebhookEvent(
            event_type=payload.get('event_type', 'unknown'),
            opportunity_id=opportunity_id,
            payload=payload,
            processed=False
        )
        db.add(webhook_event)
        db.commit()
        db.refresh(webhook_event)

        logger.info(
            f"Webhook event {webhook_event.id} stored for opportunity {opportunity_id}"
        )

        # Queue background processing
        background_tasks.add_task(
            process_webhook_event,
            webhook_event.id,
            payload
        )

        # Respond immediately to Salesforce
        return {
            "status": "accepted",
            "webhook_event_id": webhook_event.id,
            "opportunity_id": opportunity_id,
            "message": "Webhook received and queued for processing"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error receiving webhook: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Internal error: {str(e)}"
        )


async def process_webhook_event(webhook_event_id: int, payload: Dict[str, Any]):
    """
    Background task to process webhook event

    Steps:
    1. Parse webhook payload
    2. Determine if we need more data from Salesforce
    3. Get or create Slack channel
    4. Fetch Gong call summaries (if available)
    5. Fetch Slack channel history
    6. Build AI-powered update message
    7. Send to Slack
    8. Update database
    """
    from app.database import SessionLocal

    db = SessionLocal()
    orchestrator = WebhookOrchestrator(db, webhook_event_id)

    try:
        logger.info(f"Starting background processing for webhook event {webhook_event_id}")

        await orchestrator.process(payload)

        logger.info(f"Successfully processed webhook event {webhook_event_id}")

    except Exception as e:
        logger.error(
            f"Error processing webhook event {webhook_event_id}: {e}",
            exc_info=True
        )
    finally:
        db.close()


@router.get("/events")
def list_webhook_events(
    limit: int = 50,
    offset: int = 0,
    processed: bool = None,
    db: Session = Depends(get_db)
):
    """
    List webhook events for debugging and monitoring
    """
    query = db.query(WebhookEvent)

    if processed is not None:
        query = query.filter(WebhookEvent.processed == processed)

    query = query.order_by(WebhookEvent.received_at.desc())
    query = query.offset(offset).limit(limit)

    events = query.all()

    return {
        "events": [
            {
                "id": event.id,
                "event_type": event.event_type,
                "opportunity_id": event.opportunity_id,
                "received_at": event.received_at,
                "processed": event.processed,
                "processed_at": event.processed_at,
                "error": event.error
            }
            for event in events
        ],
        "total": db.query(WebhookEvent).count(),
        "limit": limit,
        "offset": offset
    }


@router.get("/events/{webhook_event_id}")
def get_webhook_event(
    webhook_event_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific webhook event
    """
    event = db.query(WebhookEvent).filter(WebhookEvent.id == webhook_event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Webhook event not found")

    return {
        "id": event.id,
        "event_type": event.event_type,
        "opportunity_id": event.opportunity_id,
        "payload": event.payload,
        "received_at": event.received_at,
        "processed": event.processed,
        "processed_at": event.processed_at,
        "error": event.error
    }

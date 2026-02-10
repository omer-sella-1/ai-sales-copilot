"""
Webhook Orchestrator
Coordinates all steps of processing a Salesforce webhook event
"""
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from app.database import WebhookEvent, ProcessingLog
from app.services.slack_channel_manager import SlackChannelManager
from app.services.salesforce_enricher import SalesforceEnricher
from app.services.gong_summarizer import GongSummarizer
from app.services.slack_history_fetcher import SlackHistoryFetcher
from app.services.update_message_builder import UpdateMessageBuilder
from app.services.slack_sender import SlackSender

logger = logging.getLogger(__name__)


class WebhookOrchestrator:
    """
    Orchestrates the entire workflow from webhook receipt to Slack message
    """

    def __init__(self, db: Session, webhook_event_id: int):
        self.db = db
        self.webhook_event_id = webhook_event_id

        # Initialize services
        self.channel_manager = SlackChannelManager(db)
        self.sf_enricher = SalesforceEnricher(db)
        self.gong_summarizer = GongSummarizer(db)
        self.slack_history = SlackHistoryFetcher(db)
        self.message_builder = UpdateMessageBuilder(db)
        self.slack_sender = SlackSender(db)

    def log_step(
        self,
        opportunity_id: str,
        step: str,
        status: str,
        details: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None
    ):
        """Log a processing step to the database"""
        log = ProcessingLog(
            webhook_event_id=self.webhook_event_id,
            opportunity_id=opportunity_id,
            step=step,
            status=status,
            details=details,
            error=error
        )
        self.db.add(log)
        self.db.commit()

        logger.info(
            f"[{opportunity_id}] Step '{step}': {status}" +
            (f" - {error}" if error else "")
        )

    async def process(self, payload: Dict[str, Any]):
        """
        Main orchestration method - processes the webhook event

        Steps:
        1. Parse webhook payload
        2. Enrich with Salesforce data if needed
        3. Get or create Slack channel
        4. Fetch Gong summaries (graceful failure)
        5. Fetch Slack channel history
        6. Build AI update message
        7. Send to Slack
        8. Mark as processed
        """
        opportunity = payload.get('opportunity', {})
        opportunity_id = opportunity.get('Id')
        event_type = payload.get('event_type', 'unknown')

        try:
            # Step 1: Parse webhook
            self.log_step(opportunity_id, 'parse', 'started')

            # Basic validation
            if not opportunity_id:
                raise ValueError("Missing opportunity ID")

            opportunity_name = opportunity.get('Name', 'Unknown')
            stage_name = opportunity.get('StageName', 'Unknown')

            self.log_step(
                opportunity_id,
                'parse',
                'success',
                details={
                    'event_type': event_type,
                    'opportunity_name': opportunity_name,
                    'stage': stage_name,
                    'field_count': len(opportunity.keys())
                }
            )

            # Step 2: Enrich with Salesforce data if needed
            self.log_step(opportunity_id, 'enrich_salesforce', 'started')

            enriched_opportunity = await self.sf_enricher.enrich_if_needed(
                opportunity,
                event_type
            )

            self.log_step(
                opportunity_id,
                'enrich_salesforce',
                'success',
                details={
                    'enriched': enriched_opportunity != opportunity,
                    'final_field_count': len(enriched_opportunity.keys())
                }
            )

            # Step 3: Get or create Slack channel
            self.log_step(opportunity_id, 'slack_channel', 'started')

            channel_info = await self.channel_manager.get_or_create_channel(
                opportunity_id,
                enriched_opportunity
            )

            self.log_step(
                opportunity_id,
                'slack_channel',
                'success',
                details={
                    'channel_id': channel_info['channel_id'],
                    'channel_name': channel_info['channel_name'],
                    'created': channel_info['created']
                }
            )

            # Step 4: Fetch Gong summaries (graceful failure)
            self.log_step(opportunity_id, 'fetch_gong', 'started')

            gong_data = None
            try:
                gong_data = await self.gong_summarizer.get_summaries(
                    opportunity_id,
                    enriched_opportunity
                )

                self.log_step(
                    opportunity_id,
                    'fetch_gong',
                    'success',
                    details={
                        'call_count': len(gong_data.get('calls', [])) if gong_data else 0
                    }
                )
            except Exception as e:
                logger.warning(f"Gong fetch failed (continuing without it): {e}")
                self.log_step(
                    opportunity_id,
                    'fetch_gong',
                    'failed',
                    error=str(e)
                )

            # Step 5: Fetch Slack channel history
            self.log_step(opportunity_id, 'fetch_slack_history', 'started')

            slack_history = await self.slack_history.fetch_history(
                channel_info['channel_id']
            )

            self.log_step(
                opportunity_id,
                'fetch_slack_history',
                'success',
                details={
                    'message_count': len(slack_history.get('messages', []))
                }
            )

            # Step 6: Build AI update message
            self.log_step(opportunity_id, 'build_message', 'started')

            message_blocks = await self.message_builder.build(
                event_type=event_type,
                opportunity=enriched_opportunity,
                gong_data=gong_data,
                slack_history=slack_history
            )

            self.log_step(
                opportunity_id,
                'build_message',
                'success',
                details={
                    'block_count': len(message_blocks)
                }
            )

            # Step 7: Send to Slack
            self.log_step(opportunity_id, 'send_slack', 'started')

            slack_response = await self.slack_sender.send(
                channel_id=channel_info['channel_id'],
                message_blocks=message_blocks,
                opportunity_id=opportunity_id,
                message_type=event_type
            )

            self.log_step(
                opportunity_id,
                'send_slack',
                'success',
                details={
                    'message_ts': slack_response.get('ts')
                }
            )

            # Step 8: Mark webhook as processed
            webhook_event = self.db.query(WebhookEvent).filter(
                WebhookEvent.id == self.webhook_event_id
            ).first()

            if webhook_event:
                webhook_event.processed = True
                webhook_event.processed_at = datetime.utcnow()
                self.db.commit()

            logger.info(f"Successfully completed processing for opportunity {opportunity_id}")

        except Exception as e:
            logger.error(
                f"Error processing webhook for opportunity {opportunity_id}: {e}",
                exc_info=True
            )

            # Log final error
            self.log_step(
                opportunity_id,
                'process',
                'failed',
                error=str(e)
            )

            # Mark webhook as processed with error
            webhook_event = self.db.query(WebhookEvent).filter(
                WebhookEvent.id == self.webhook_event_id
            ).first()

            if webhook_event:
                webhook_event.processed = True
                webhook_event.processed_at = datetime.utcnow()
                webhook_event.error = str(e)
                self.db.commit()

            raise

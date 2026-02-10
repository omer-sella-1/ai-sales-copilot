"""
Slack Sender
Sends messages to Slack and records them in database
"""
import logging
from typing import Dict, Any, List
from datetime import datetime
from sqlalchemy.orm import Session

from app.database import SlackMessage
from services.slack import SlackService

logger = logging.getLogger(__name__)


class SlackSender:
    """
    Sends messages to Slack channels and tracks them
    """

    def __init__(self, db: Session):
        self.db = db
        self.slack = SlackService()

    async def send(
        self,
        channel_id: str,
        message_blocks: List[Dict[str, Any]],
        opportunity_id: str,
        message_type: str
    ) -> Dict[str, Any]:
        """
        Send message to Slack channel

        Args:
            channel_id: Slack channel ID
            message_blocks: Slack Block Kit blocks
            opportunity_id: Salesforce opportunity ID
            message_type: Type of message

        Returns:
            Slack API response
        """
        try:
            logger.info(f"Sending message to Slack channel {channel_id}")

            # Send to Slack
            response = await self.slack.post_message(
                channel_id,
                blocks=message_blocks
            )

            message_ts = response.get('ts')

            if not message_ts:
                raise ValueError("No timestamp in Slack response")

            # Record in database
            slack_message = SlackMessage(
                opportunity_id=opportunity_id,
                slack_channel_id=channel_id,
                slack_message_ts=message_ts,
                message_type=message_type,
                message_content=message_blocks
            )
            self.db.add(slack_message)
            self.db.commit()

            logger.info(
                f"Message sent to Slack (ts: {message_ts}) and recorded in database"
            )

            return response

        except Exception as e:
            logger.error(f"Error sending Slack message: {e}", exc_info=True)
            raise

    async def update_message(
        self,
        channel_id: str,
        message_ts: str,
        message_blocks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Update an existing Slack message

        Args:
            channel_id: Slack channel ID
            message_ts: Message timestamp (Slack message ID)
            message_blocks: Updated Slack Block Kit blocks

        Returns:
            Slack API response
        """
        try:
            logger.info(f"Updating Slack message {message_ts} in channel {channel_id}")

            response = await self.slack.update_message(
                channel_id,
                message_ts,
                blocks=message_blocks
            )

            logger.info(f"Message {message_ts} updated successfully")

            return response

        except Exception as e:
            logger.error(f"Error updating Slack message: {e}", exc_info=True)
            raise

    async def add_reaction(
        self,
        channel_id: str,
        message_ts: str,
        emoji: str
    ) -> Dict[str, Any]:
        """
        Add emoji reaction to a message

        Args:
            channel_id: Slack channel ID
            message_ts: Message timestamp
            emoji: Emoji name (without colons)

        Returns:
            Slack API response
        """
        try:
            response = await self.slack.add_reaction(
                channel_id,
                message_ts,
                emoji
            )

            logger.info(f"Added :{emoji}: reaction to message {message_ts}")

            return response

        except Exception as e:
            logger.error(f"Error adding reaction: {e}", exc_info=True)
            raise

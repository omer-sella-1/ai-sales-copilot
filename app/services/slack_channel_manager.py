"""
Slack Channel Manager
Creates and manages Slack channels for opportunities
"""
import logging
import re
from typing import Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import OpportunityChannelMapping
from services.slack import SlackService

logger = logging.getLogger(__name__)


class SlackChannelManager:
    """
    Manages Slack channel creation and mapping for opportunities
    """

    def __init__(self, db: Session):
        self.db = db
        self.slack = SlackService()

    def _sanitize_channel_name(self, opportunity_name: str, opportunity_id: str) -> str:
        """
        Convert opportunity name to valid Slack channel name

        Rules:
        - Lowercase only
        - Max 80 characters
        - Only alphanumeric, hyphens, underscores
        - Must start with lowercase letter or number
        """
        # Remove special characters, keep alphanumeric and spaces
        cleaned = re.sub(r'[^a-zA-Z0-9\s-]', '', opportunity_name)

        # Replace spaces with hyphens
        cleaned = cleaned.replace(' ', '-')

        # Convert to lowercase
        cleaned = cleaned.lower()

        # Remove consecutive hyphens
        cleaned = re.sub(r'-+', '-', cleaned)

        # Trim to reasonable length (leave room for prefix)
        cleaned = cleaned[:50]

        # Remove leading/trailing hyphens
        cleaned = cleaned.strip('-')

        # If empty or starts with non-alphanumeric, use ID
        if not cleaned or not cleaned[0].isalnum():
            cleaned = f"opp-{opportunity_id[:8]}"
        else:
            # Prefix with "opp-"
            cleaned = f"opp-{cleaned}"

        return cleaned

    async def get_or_create_channel(
        self,
        opportunity_id: str,
        opportunity: Dict[str, Any]
    ) -> Dict[str, str]:
        """
        Get existing Slack channel for opportunity or create new one

        Returns:
            Dict with:
                - channel_id: Slack channel ID
                - channel_name: Slack channel name
                - created: bool, True if newly created
        """
        # Check if mapping already exists
        existing_mapping = self.db.query(OpportunityChannelMapping).filter(
            OpportunityChannelMapping.opportunity_id == opportunity_id
        ).first()

        if existing_mapping:
            logger.info(
                f"Using existing channel {existing_mapping.slack_channel_name} "
                f"for opportunity {opportunity_id}"
            )
            return {
                "channel_id": existing_mapping.slack_channel_id,
                "channel_name": existing_mapping.slack_channel_name,
                "created": False
            }

        # Create new channel
        opportunity_name = opportunity.get('Name', 'Unknown Opportunity')
        account_name = opportunity.get('Account', {}).get('Name') if isinstance(
            opportunity.get('Account'), dict
        ) else None

        channel_name = self._sanitize_channel_name(opportunity_name, opportunity_id)

        logger.info(f"Creating new Slack channel: {channel_name}")

        try:
            # Create channel via Slack API
            channel = await self.slack.create_channel(
                channel_name,
                is_private=True  # Private channels for opportunity discussions
            )

            channel_id = channel['id']
            created_new = True

        except Exception as e:
            # Check if error is because channel name is taken
            error_str = str(e)
            if 'name_taken' in error_str:
                logger.info(
                    f"Channel {channel_name} already exists, looking it up..."
                )

                # Find the existing channel
                existing_channel = await self.slack.find_channel_by_name(channel_name)

                if existing_channel:
                    channel_id = existing_channel['id']
                    created_new = False

                    logger.info(
                        f"Found existing channel {channel_name} (ID: {channel_id}), "
                        f"will reuse for opportunity {opportunity_id}"
                    )
                else:
                    logger.error(
                        f"Channel {channel_name} is taken but couldn't find it"
                    )
                    raise
            else:
                # Different error, re-raise
                logger.error(f"Error creating Slack channel: {e}", exc_info=True)
                raise

        # Configure channel (whether new or existing)
        try:
            # Set channel topic
            topic = f"Opportunity: {opportunity_name}"
            if account_name:
                topic += f" | Account: {account_name}"

            stage = opportunity.get('StageName')
            if stage:
                topic += f" | Stage: {stage}"

            amount = opportunity.get('Amount')
            if amount:
                topic += f" | Amount: ${amount:,.0f}"

            await self.slack.set_channel_topic(channel_id, topic)

            # Set channel description
            description = f"Auto-created for Salesforce Opportunity: {opportunity_id}"
            await self.slack.set_channel_description(channel_id, description)

            # Invite opportunity owner to channel (if not already member)
            await self._invite_owner_to_channel(channel_id, opportunity)

            # Post welcome message only if we created a new channel
            if created_new:
                await self._post_welcome_message(channel_id, opportunity_id, opportunity_name)

            # Save mapping to database
            mapping = OpportunityChannelMapping(
                opportunity_id=opportunity_id,
                opportunity_name=opportunity_name,
                slack_channel_id=channel_id,
                slack_channel_name=channel_name,
                account_id=opportunity.get('AccountId'),
                account_name=account_name
            )
            self.db.add(mapping)
            self.db.commit()

            logger.info(
                f"{'Created' if created_new else 'Using existing'} channel "
                f"{channel_name} (ID: {channel_id}) for opportunity {opportunity_id}"
            )

            return {
                "channel_id": channel_id,
                "channel_name": channel_name,
                "created": created_new
            }

        except Exception as e:
            logger.error(f"Error configuring Slack channel: {e}", exc_info=True)
            raise

    async def _invite_owner_to_channel(
        self,
        channel_id: str,
        opportunity: Dict[str, Any]
    ):
        """
        Invite opportunity owner to the Slack channel

        Args:
            channel_id: Slack channel ID
            opportunity: Opportunity data with Owner information
        """
        # Get owner email from opportunity data
        owner_email = None

        # Try nested Owner object first (from enriched data)
        if isinstance(opportunity.get('Owner'), dict):
            owner_email = opportunity['Owner'].get('Email')

        # Fallback to direct field (if webhook provides it)
        if not owner_email:
            owner_email = opportunity.get('Owner.Email')

        if not owner_email:
            logger.warning(
                f"No owner email found for opportunity, cannot invite to channel {channel_id}"
            )
            return

        logger.info(f"Inviting owner {owner_email} to channel {channel_id}")

        # Look up Slack user by email
        user_id = await self.slack.lookup_user_by_email(owner_email)

        if not user_id:
            logger.warning(
                f"Could not find Slack user for email {owner_email}, "
                f"owner not invited to channel {channel_id}"
            )
            return

        # Invite user to channel
        success = await self.slack.invite_user_to_channel(channel_id, user_id)

        if success:
            logger.info(f"Successfully invited {owner_email} to channel {channel_id}")
        else:
            logger.warning(f"Failed to invite {owner_email} to channel {channel_id}")

    async def _post_welcome_message(
        self,
        channel_id: str,
        opportunity_id: str,
        opportunity_name: str
    ):
        """Post a welcome message to the newly created channel"""
        message_blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"🎯 {opportunity_name}",
                    "emoji": True
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": (
                        f"Welcome to the Slack channel for *{opportunity_name}*!\n\n"
                        f"This channel will receive automated updates from Salesforce, "
                        f"including AI-powered summaries of Gong calls and deal progression.\n\n"
                        f"*Salesforce Opportunity ID:* `{opportunity_id}`"
                    )
                }
            },
            {
                "type": "divider"
            },
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": f"Created by AI Sales Copilot | {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"
                    }
                ]
            }
        ]

        await self.slack.post_message(channel_id, blocks=message_blocks)

    async def update_channel_topic(
        self,
        opportunity_id: str,
        opportunity: Dict[str, Any]
    ):
        """Update channel topic when opportunity changes"""
        mapping = self.db.query(OpportunityChannelMapping).filter(
            OpportunityChannelMapping.opportunity_id == opportunity_id
        ).first()

        if not mapping:
            logger.warning(f"No channel mapping found for opportunity {opportunity_id}")
            return

        opportunity_name = opportunity.get('Name', 'Unknown Opportunity')
        account_name = opportunity.get('Account', {}).get('Name') if isinstance(
            opportunity.get('Account'), dict
        ) else None

        topic = f"Opportunity: {opportunity_name}"
        if account_name:
            topic += f" | Account: {account_name}"

        stage = opportunity.get('StageName')
        if stage:
            topic += f" | Stage: {stage}"

        amount = opportunity.get('Amount')
        if amount:
            topic += f" | Amount: ${amount:,.0f}"

        try:
            await self.slack.set_channel_topic(mapping.slack_channel_id, topic)
            logger.info(f"Updated topic for channel {mapping.slack_channel_name}")
        except Exception as e:
            logger.error(f"Error updating channel topic: {e}", exc_info=True)

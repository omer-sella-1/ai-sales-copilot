"""
Slack Service
Wrapper around Slack SDK for bot operations
"""
import logging
from typing import List, Dict, Any, Optional
from slack_sdk.web.async_client import AsyncWebClient
from config import config

logger = logging.getLogger(__name__)


class SlackService:
    """
    Service for interacting with Slack API
    """

    def __init__(self):
        self.client = AsyncWebClient(token=config.SLACK_BOT_TOKEN)
        logger.info("SlackService initialized")

    async def create_channel(self, name: str, is_private: bool = True) -> Dict[str, Any]:
        """
        Create a new Slack channel

        Args:
            name: Channel name (must be lowercase, no spaces)
            is_private: Whether to create a private channel

        Returns:
            Channel information dict
        """
        try:
            response = await self.client.conversations_create(
                name=name,
                is_private=is_private
            )
            logger.info(f"Created channel: {name} (ID: {response['channel']['id']})")
            return response['channel']
        except Exception as e:
            logger.error(f"Failed to create channel {name}: {e}")
            raise

    async def set_channel_topic(self, channel_id: str, topic: str) -> None:
        """Set channel topic"""
        try:
            await self.client.conversations_setTopic(
                channel=channel_id,
                topic=topic
            )
            logger.info(f"Set topic for channel {channel_id}")
        except Exception as e:
            logger.error(f"Failed to set topic for {channel_id}: {e}")
            raise

    async def set_channel_description(self, channel_id: str, purpose: str) -> None:
        """Set channel description/purpose"""
        try:
            await self.client.conversations_setPurpose(
                channel=channel_id,
                purpose=purpose
            )
            logger.info(f"Set description for channel {channel_id}")
        except Exception as e:
            logger.error(f"Failed to set description for {channel_id}: {e}")
            raise

    async def post_message(
        self,
        channel: str,
        text: Optional[str] = None,
        blocks: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Post a message to a channel

        Args:
            channel: Channel ID or name
            text: Plain text message
            blocks: Slack Block Kit blocks

        Returns:
            Message response
        """
        try:
            response = await self.client.chat_postMessage(
                channel=channel,
                text=text,
                blocks=blocks
            )
            logger.info(f"Posted message to {channel}")
            return response
        except Exception as e:
            logger.error(f"Failed to post message to {channel}: {e}")
            raise

    async def update_message(
        self,
        channel: str,
        ts: str,
        text: Optional[str] = None,
        blocks: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Update an existing message

        Args:
            channel: Channel ID
            ts: Message timestamp
            text: Updated text
            blocks: Updated blocks

        Returns:
            Update response
        """
        try:
            response = await self.client.chat_update(
                channel=channel,
                ts=ts,
                text=text,
                blocks=blocks
            )
            logger.info(f"Updated message in {channel}")
            return response
        except Exception as e:
            logger.error(f"Failed to update message in {channel}: {e}")
            raise

    async def add_reaction(self, channel: str, timestamp: str, emoji: str) -> Dict[str, Any]:
        """
        Add emoji reaction to a message

        Args:
            channel: Channel ID
            timestamp: Message timestamp
            emoji: Emoji name (without colons)

        Returns:
            Reaction response
        """
        try:
            response = await self.client.reactions_add(
                channel=channel,
                timestamp=timestamp,
                name=emoji
            )
            logger.info(f"Added reaction {emoji} to message in {channel}")
            return response
        except Exception as e:
            logger.error(f"Failed to add reaction to {channel}: {e}")
            raise

    async def get_channel_history(
        self,
        channel_id: str,
        limit: int = 100,
        oldest: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Fetch message history from a channel

        Args:
            channel_id: Channel ID
            limit: Number of messages to fetch
            oldest: Only messages after this timestamp

        Returns:
            List of message dicts
        """
        try:
            response = await self.client.conversations_history(
                channel=channel_id,
                limit=limit,
                oldest=oldest
            )
            messages = response.get('messages', [])
            logger.info(f"Fetched {len(messages)} messages from {channel_id}")
            return messages
        except Exception as e:
            logger.error(f"Failed to fetch history from {channel_id}: {e}")
            raise

    async def lookup_user_by_email(self, email: str) -> Optional[str]:
        """
        Look up Slack user ID by email address

        Args:
            email: User's email address

        Returns:
            User ID if found, None otherwise
        """
        try:
            response = await self.client.users_lookupByEmail(email=email)
            user_id = response.get('user', {}).get('id')
            logger.info(f"Found Slack user {user_id} for email {email}")
            return user_id
        except Exception as e:
            logger.warning(f"Could not find Slack user for email {email}: {e}")
            return None

    async def invite_user_to_channel(self, channel_id: str, user_id: str) -> bool:
        """
        Invite a user to a channel

        Args:
            channel_id: Channel ID
            user_id: User ID to invite

        Returns:
            True if successful, False otherwise
        """
        try:
            await self.client.conversations_invite(
                channel=channel_id,
                users=user_id
            )
            logger.info(f"Invited user {user_id} to channel {channel_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to invite user {user_id} to channel {channel_id}: {e}")
            return False

    async def find_channel_by_name(self, channel_name: str) -> Optional[Dict[str, Any]]:
        """
        Find a channel by name

        Args:
            channel_name: Channel name to search for

        Returns:
            Channel dict if found, None otherwise
        """
        try:
            # List all channels (public and private)
            response = await self.client.conversations_list(
                types="public_channel,private_channel",
                limit=1000
            )

            channels = response.get('channels', [])

            # Find channel by name
            for channel in channels:
                if channel.get('name') == channel_name:
                    logger.info(f"Found existing channel: {channel_name} (ID: {channel['id']})")
                    return channel

            logger.warning(f"Channel not found: {channel_name}")
            return None

        except Exception as e:
            logger.error(f"Failed to find channel {channel_name}: {e}")
            return None

"""
Slack History Fetcher
Fetches previous messages from Slack channel to provide context
"""
import logging
from typing import Dict, Any, List
from sqlalchemy.orm import Session

from services.slack import SlackService

logger = logging.getLogger(__name__)


class SlackHistoryFetcher:
    """
    Fetches Slack channel history to provide context for AI message generation
    """

    def __init__(self, db: Session):
        self.db = db
        self.slack = SlackService()

    async def fetch_history(
        self,
        channel_id: str,
        limit: int = 50
    ) -> Dict[str, Any]:
        """
        Fetch recent message history from Slack channel

        Args:
            channel_id: Slack channel ID
            limit: Max number of messages to fetch

        Returns:
            Dict with:
            {
                'message_count': int,
                'messages': [
                    {
                        'ts': str,
                        'user': str,
                        'text': str,
                        'is_bot': bool,
                        'timestamp': str
                    },
                    ...
                ],
                'summary': str  # Brief summary of recent discussion
            }
        """
        try:
            logger.info(f"Fetching history from Slack channel {channel_id}")

            # Fetch messages
            messages = await self.slack.get_channel_history(
                channel_id,
                limit=limit
            )

            if not messages:
                logger.info(f"No message history found for channel {channel_id}")
                return {
                    'message_count': 0,
                    'messages': [],
                    'summary': 'This is a new channel with no previous messages.'
                }

            # Filter out bot messages (except our own) and system messages
            user_messages = [
                msg for msg in messages
                if not msg.get('subtype') and msg.get('text')
            ]

            logger.info(
                f"Fetched {len(messages)} total messages, "
                f"{len(user_messages)} user messages from channel {channel_id}"
            )

            # Generate brief summary
            summary = self._generate_summary(user_messages)

            return {
                'message_count': len(user_messages),
                'messages': user_messages[:20],  # Limit to last 20 for context
                'summary': summary
            }

        except Exception as e:
            logger.error(
                f"Error fetching Slack history for channel {channel_id}: {e}",
                exc_info=True
            )
            return {
                'message_count': 0,
                'messages': [],
                'summary': 'Could not fetch channel history.'
            }

    def _generate_summary(self, messages: List[Dict[str, Any]]) -> str:
        """
        Generate a brief summary of recent channel activity

        Args:
            messages: List of Slack messages

        Returns:
            Summary string
        """
        if not messages:
            return "No previous messages in this channel."

        message_count = len(messages)

        # Count unique participants
        users = set()
        for msg in messages:
            user = msg.get('user')
            if user:
                users.add(user)

        user_count = len(users)

        # Find most recent non-bot message
        recent_msg = None
        for msg in messages[:5]:  # Check last 5 messages
            if not msg.get('is_bot'):
                recent_msg = msg.get('text', '')[:100]  # First 100 chars
                break

        summary = f"{message_count} messages from {user_count} participant(s)."

        if recent_msg:
            summary += f"\n\nMost recent: \"{recent_msg}...\""

        return summary

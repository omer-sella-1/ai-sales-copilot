"""
Gong Call Summarizer
Fetches and summarizes Gong calls related to an opportunity
"""
import logging
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from services.gong import GongService

logger = logging.getLogger(__name__)


class GongSummarizer:
    """
    Fetches Gong call data and AI summaries for opportunities
    """

    def __init__(self, db: Session):
        self.db = db
        self.gong = GongService()

    async def get_summaries(
        self,
        opportunity_id: str,
        opportunity: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Get Gong call summaries for the opportunity

        Args:
            opportunity_id: Salesforce opportunity ID
            opportunity: Full opportunity data

        Returns:
            Dict with Gong data:
            {
                'call_count': int,
                'calls': [
                    {
                        'id': str,
                        'title': str,
                        'date': str,
                        'duration': int,
                        'participants': [...],
                        'summary': str,
                        'key_topics': [...],
                        'action_items': [...]
                    },
                    ...
                ],
                'aggregate_insights': {
                    'sentiment_trend': str,
                    'key_concerns': [...],
                    'positive_signals': [...],
                    'next_steps': [...]
                }
            }

            Returns None if no Gong data available or error occurs
        """
        try:
            # Get AccountId from opportunity
            account_id = opportunity.get('AccountId')

            if not account_id:
                logger.info(
                    f"No AccountId found for opportunity {opportunity_id}, "
                    f"cannot fetch Gong calls"
                )
                return None

            # Get Gong Call IDs from Salesforce (via Gong integration junction table)
            logger.info(
                f"Fetching Gong Call IDs from Salesforce for account {account_id}"
            )

            from services.salesforce import SalesforceService
            salesforce = SalesforceService()

            call_ids = await salesforce.get_gong_call_ids(account_id)

            if not call_ids:
                logger.info(
                    f"No Gong calls found in Salesforce for account {account_id}"
                )
                return None

            logger.info(
                f"Found {len(call_ids)} Gong call IDs for account {account_id}, "
                f"fetching from Gong API..."
            )

            # Fetch calls from Gong with AI content
            calls = await self.gong.get_calls_by_ids(call_ids)

            if not calls:
                logger.info(f"No Gong calls found for opportunity {opportunity_id}")
                return None

            logger.info(f"Found {len(calls)} Gong calls for opportunity {opportunity_id}")

            # Format calls with AI content from Gong
            summarized_calls = []
            for call in calls[:10]:  # Limit to 10 most recent
                try:
                    # Extract metadata
                    metadata = call.get('metaData', {})
                    call_id = metadata.get('id')
                    title = metadata.get('title', 'Untitled Call')
                    started = metadata.get('started')
                    duration = metadata.get('duration')
                    url = metadata.get('url', '')

                    # Extract AI content
                    content = call.get('content', {})
                    brief = content.get('brief', '')
                    key_points_raw = content.get('keyPoints', [])
                    key_points = [kp.get('text', '') for kp in key_points_raw if kp.get('text')]

                    # Extract participant names
                    participants = []
                    parties = call.get('parties', [])
                    for party in parties:
                        name = party.get('name', 'Unknown')
                        participants.append(name)

                    # Create 1-2 sentence summary for UI
                    if brief:
                        sentences = brief.split(". ")
                        ui_summary = ". ".join(sentences[:2])
                        if not ui_summary.endswith("."):
                            ui_summary += "."
                    else:
                        ui_summary = title

                    summarized_calls.append({
                        'id': call_id,
                        'title': title,
                        'date': started,
                        'duration': duration,
                        'url': url,
                        'participants': participants,
                        'summary': ui_summary,    # Short summary for display
                        'full_brief': brief,      # Full Gong AI summary for Gemini
                        'key_points': key_points  # Gong AI key points for Gemini
                    })

                    logger.info(f"✓ Formatted call {call_id} with Gong AI content")

                except Exception as e:
                    logger.warning(f"Error formatting call: {e}")
                    continue
                    continue

            if not summarized_calls:
                logger.info(f"No call summaries available for opportunity {opportunity_id}")
                return None

            # Generate aggregate insights across all calls
            aggregate_insights = self._generate_aggregate_insights(summarized_calls)

            return {
                'call_count': len(summarized_calls),
                'calls': summarized_calls,
                'aggregate_insights': aggregate_insights
            }

        except Exception as e:
            logger.error(
                f"Error fetching Gong summaries for opportunity {opportunity_id}: {e}",
                exc_info=True
            )
            # Return None to allow graceful failure
            return None

    def _get_account_name(self, opportunity: Dict[str, Any]) -> Optional[str]:
        """Extract account name from opportunity data"""
        # Try nested Account object first
        if isinstance(opportunity.get('Account'), dict):
            return opportunity['Account'].get('Name')

        # Fallback to looking for Account_Name or similar fields
        return None

    def _get_contact_names(self, opportunity: Dict[str, Any]) -> List[str]:
        """Extract contact names from opportunity data"""
        contacts = []

        # Champion
        champion = opportunity.get('Champion__c')
        if champion and isinstance(champion, dict):
            name = champion.get('Name')
            if name:
                contacts.append(name)

        # Economic Buyer
        economic_buyer = opportunity.get('Economic_Buyer__c')
        if economic_buyer and isinstance(economic_buyer, dict):
            name = economic_buyer.get('Name')
            if name:
                contacts.append(name)

        # Primary Contact
        contact = opportunity.get('Contact')
        if contact and isinstance(contact, dict):
            name = contact.get('Name')
            if name:
                contacts.append(name)

        return contacts

    def _generate_aggregate_insights(
        self,
        calls: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate insights across all calls

        Analyzes:
        - Sentiment trends
        - Common concerns/objections
        - Positive signals
        - Recommended next steps
        """
        insights = {
            'sentiment_trend': 'neutral',
            'key_concerns': [],
            'positive_signals': [],
            'next_steps': []
        }

        if not calls:
            return insights

        # Analyze sentiment trend
        sentiments = [call.get('sentiment') for call in calls if call.get('sentiment')]
        if sentiments:
            # Simple majority vote
            positive = sum(1 for s in sentiments if s == 'positive')
            negative = sum(1 for s in sentiments if s == 'negative')

            if positive > negative:
                insights['sentiment_trend'] = 'improving'
            elif negative > positive:
                insights['sentiment_trend'] = 'declining'
            else:
                insights['sentiment_trend'] = 'neutral'

        # Aggregate topics/concerns
        all_topics = []
        for call in calls:
            topics = call.get('key_topics', [])
            all_topics.extend(topics)

        # Find most common topics (simple frequency count)
        topic_counts = {}
        for topic in all_topics:
            topic_counts[topic] = topic_counts.get(topic, 0) + 1

        # Sort by frequency
        sorted_topics = sorted(
            topic_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )

        # Top 5 concerns/topics
        insights['key_concerns'] = [topic for topic, _ in sorted_topics[:5]]

        # Aggregate action items
        all_actions = []
        for call in calls:
            actions = call.get('action_items', [])
            all_actions.extend(actions)

        # Deduplicate and take most recent
        insights['next_steps'] = list(set(all_actions))[:5]

        return insights

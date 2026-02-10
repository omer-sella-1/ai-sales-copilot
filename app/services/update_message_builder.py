"""
Update Message Builder
Uses Gemini AI to build intelligent Slack update messages
"""
import logging
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from services.gemini import GeminiService
from config import config

logger = logging.getLogger(__name__)


class UpdateMessageBuilder:
    """
    Builds AI-powered Slack messages with insights and context
    """

    def __init__(self, db: Session):
        self.db = db
        self.gemini = GeminiService()

    async def build(
        self,
        event_type: str,
        opportunity: Dict[str, Any],
        gong_data: Optional[Dict[str, Any]],
        slack_history: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Build Slack message blocks using AI

        Args:
            event_type: Type of event ('opportunity_created', 'stage_changed', etc.)
            opportunity: Full opportunity data from Salesforce
            gong_data: Gong call summaries (may be None)
            slack_history: Recent Slack channel messages

        Returns:
            List of Slack Block Kit blocks
        """
        try:
            logger.info(f"Building update message for {event_type}")

            # Build context for AI
            context = self._build_context(
                event_type,
                opportunity,
                gong_data,
                slack_history
            )

            # Generate AI insights
            ai_insights = await self.gemini.generate_update(context)

            # Build Slack blocks
            blocks = self._build_slack_blocks(
                event_type,
                opportunity,
                gong_data,
                ai_insights
            )

            logger.info(f"Built {len(blocks)} Slack blocks for message")

            return blocks

        except Exception as e:
            logger.error(f"Error building update message: {e}", exc_info=True)

            # Fallback to basic message if AI fails
            return self._build_fallback_message(event_type, opportunity)

    def _build_context(
        self,
        event_type: str,
        opportunity: Dict[str, Any],
        gong_data: Optional[Dict[str, Any]],
        slack_history: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Build context object for AI generation

        Returns comprehensive context for Gemini to analyze
        """
        context = {
            'event_type': event_type,
            'opportunity': {
                'id': opportunity.get('Id'),
                'name': opportunity.get('Name'),
                'account': opportunity.get('Account', {}).get('Name') if isinstance(
                    opportunity.get('Account'), dict
                ) else None,
                'stage': opportunity.get('StageName'),
                'amount': opportunity.get('Amount'),
                'close_date': str(opportunity.get('CloseDate')) if opportunity.get('CloseDate') else None,
                'probability': opportunity.get('Probability'),
                'type': opportunity.get('Type'),
                'next_step': opportunity.get('NextStep'),
                'description': opportunity.get('Description'),

                # Pain and value
                'customer_pain': opportunity.get('Customer_Pain__c'),
                'why_torq': opportunity.get('Why_Torq__c'),
                'why_now': opportunity.get('Why_Now__c'),

                # MEDDICC
                'meddicc_score': opportunity.get('MEDDICC_Score__c'),
                'champion_score': opportunity.get('Champion_Score__c'),
                'metrics_score': opportunity.get('Metrics_Score__c'),
                'decision_criteria_score': opportunity.get('Decision_Criteria__c'),

                # POC
                'poc_status': opportunity.get('POC_Status__c'),
                'poc_summary': opportunity.get('POC_Summary__c'),

                # Competition
                'competitor': opportunity.get('Competitor__c'),
                'competitive': opportunity.get('Competitive__c'),

                # Blockers
                'potential_blockers': opportunity.get('Potential_Blockers__c'),

                # Next steps history
                'next_step_history': opportunity.get('Next_Step_History_1__c'),
            },
            'gong': gong_data,
            'slack_context': {
                'message_count': slack_history.get('message_count', 0),
                'summary': slack_history.get('summary', 'No previous messages')
            }
        }

        return context

    def _build_slack_blocks(
        self,
        event_type: str,
        opportunity: Dict[str, Any],
        gong_data: Optional[Dict[str, Any]],
        ai_insights: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Build Slack Block Kit blocks for the message

        Creates a rich, formatted message with:
        - Header with opportunity name and event
        - Key metrics
        - AI-generated insights
        - Gong call summaries (if available)
        - Next steps
        - Links to Salesforce/Gong
        """
        blocks = []

        # Header
        event_emoji = self._get_event_emoji(event_type)
        header_text = self._get_header_text(event_type, opportunity)

        blocks.append({
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": f"{event_emoji} {header_text}",
                "emoji": True
            }
        })

        # Key Metrics Section
        blocks.append({
            "type": "section",
            "fields": self._build_key_metrics(opportunity)
        })

        blocks.append({"type": "divider"})

        # AI Insights Section
        # Handle both dict and string responses from Gemini
        if isinstance(ai_insights, dict):
            insights_text = ai_insights.get('summary', 'No insights available')
        else:
            # Gemini returned raw text string
            insights_text = ai_insights or 'No insights available'

        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*🤖 AI Analysis*\n{insights_text}"
            }
        })

        # Note: Gong data is used as context for AI generation,
        # but not displayed separately to keep messages clean

        # Next Steps Section
        # Handle both dict and string responses
        if isinstance(ai_insights, dict):
            next_steps = ai_insights.get('recommended_actions', [])
        else:
            next_steps = []

        if next_steps or opportunity.get('NextStep'):
            blocks.append({"type": "divider"})
            blocks.append(self._build_next_steps_section(opportunity, next_steps))

        # Links Section
        blocks.append({"type": "divider"})
        blocks.append(self._build_links_section(opportunity))

        # Footer
        blocks.append({
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": f"AI Sales Copilot • Updated from Salesforce • {event_type}"
                }
            ]
        })

        return blocks

    def _build_key_metrics(self, opportunity: Dict[str, Any]) -> List[Dict[str, str]]:
        """Build key metrics fields for Slack message"""
        fields = []

        # Stage
        stage = opportunity.get('StageName')
        if stage:
            fields.append({
                "type": "mrkdwn",
                "text": f"*Stage:*\n{stage}"
            })

        # Amount
        amount = opportunity.get('Amount')
        if amount:
            fields.append({
                "type": "mrkdwn",
                "text": f"*Amount:*\n${amount:,.0f}"
            })

        # Close Date
        close_date = opportunity.get('CloseDate')
        if close_date:
            fields.append({
                "type": "mrkdwn",
                "text": f"*Close Date:*\n{close_date}"
            })

        # Probability
        probability = opportunity.get('Probability')
        if probability:
            fields.append({
                "type": "mrkdwn",
                "text": f"*Probability:*\n{probability}%"
            })

        # MEDDICC Score
        meddicc = opportunity.get('MEDDICC_Score__c')
        if meddicc:
            fields.append({
                "type": "mrkdwn",
                "text": f"*MEDDICC:*\n{meddicc}/100"
            })

        # Owner
        owner = opportunity.get('Owner', {}).get('Name') if isinstance(
            opportunity.get('Owner'), dict
        ) else None
        if owner:
            fields.append({
                "type": "mrkdwn",
                "text": f"*Owner:*\n{owner}"
            })

        return fields

    def _build_gong_section(self, gong_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Build Gong calls section"""
        blocks = []

        call_count = gong_data.get('call_count', 0)
        calls = gong_data.get('calls', [])

        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*📞 Recent Gong Calls ({call_count})*"
            }
        })

        # Show up to 3 most recent calls
        for call in calls[:3]:
            call_text = (
                f"*{call.get('title', 'Untitled')}*\n"
                f"_{call.get('date', 'Unknown date')}_\n"
                f"{call.get('summary', 'No summary available')}"
            )

            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": call_text
                }
            })

        # Aggregate insights
        insights = gong_data.get('aggregate_insights', {})
        if insights.get('key_concerns'):
            concerns = '\n'.join([f"• {c}" for c in insights['key_concerns'][:3]])
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Key Topics:*\n{concerns}"
                }
            })

        return blocks

    def _build_next_steps_section(
        self,
        opportunity: Dict[str, Any],
        ai_recommended: List[str]
    ) -> Dict[str, Any]:
        """Build next steps section"""
        next_step = opportunity.get('NextStep', '')

        text = "*📋 Next Steps*\n"

        if next_step:
            text += f"• {next_step}\n"

        if ai_recommended:
            text += "\n*AI Recommended:*\n"
            for step in ai_recommended[:3]:
                text += f"• {step}\n"

        return {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": text.strip()
            }
        }

    def _build_links_section(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        """Build links section"""
        opp_id = opportunity.get('Id')

        # Salesforce link using configured instance URL
        sf_link = f"{config.SALESFORCE_INSTANCE_URL}/lightning/r/Opportunity/{opp_id}/view"

        text = f"<{sf_link}|View in Salesforce>"

        # Add other links if available
        close_plan = opportunity.get('Close_Plan__c')
        if close_plan:
            text += f" • <{close_plan}|Close Plan>"

        jira_poc = opportunity.get('Jira_POC_Link__c')
        if jira_poc:
            text += f" • <{jira_poc}|POC Jira>"

        return {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": text
            }
        }

    def _get_event_emoji(self, event_type: str) -> str:
        """Get emoji for event type"""
        emoji_map = {
            'opportunity_created': '🆕',
            'stage_changed': '📈',
            'amount_changed': '💰',
            'close_date_changed': '📅',
            'field_updated': '✏️',
        }
        return emoji_map.get(event_type, '🔔')

    def _get_header_text(self, event_type: str, opportunity: Dict[str, Any]) -> str:
        """Get header text for event"""
        opp_name = opportunity.get('Name', 'Unknown Opportunity')

        if event_type == 'opportunity_created':
            return f"New Opportunity: {opp_name}"
        elif event_type == 'stage_changed':
            stage = opportunity.get('StageName', 'Unknown')
            return f"{opp_name} → {stage}"
        else:
            return f"{opp_name} Updated"

    def _build_fallback_message(
        self,
        event_type: str,
        opportunity: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Build simple fallback message if AI generation fails"""
        opp_name = opportunity.get('Name', 'Unknown Opportunity')
        stage = opportunity.get('StageName', 'Unknown')
        amount = opportunity.get('Amount')

        text = f"*{opp_name}*\n"
        text += f"Stage: {stage}\n"

        if amount:
            text += f"Amount: ${amount:,.0f}\n"

        return [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": text
                }
            }
        ]

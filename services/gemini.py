"""
Gemini Service for Closer Bot

Phase 1 methods:
- Smart completion (complex reasoning)
- Fast completion (quick summaries)
- Generate context blast
- Analyze MEDDICC gaps
"""

import httpx
import os
import logging
from datetime import datetime
from typing import Optional, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from services.sales_stage_extractor import sales_stage_extractor

logger = logging.getLogger(__name__)

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiError(Exception):
    """Base exception for Gemini API errors"""
    pass


class GeminiService:
    """Gemini API client for Closer Bot Phase 1"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GOOGLE_GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_GEMINI_API_KEY is required")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(httpx.HTTPStatusError),
        reraise=True
    )
    async def _generate_content(
        self,
        model: str,
        system_instruction: str,
        user_prompt: str,
        temperature: float = 0.4,
        response_schema: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Internal method to call Gemini API"""
        try:
            payload = {
                "system_instruction": {
                    "parts": [{"text": system_instruction}]
                },
                "contents": [{
                    "role": "user",
                    "parts": [{"text": user_prompt}]
                }],
                "generationConfig": {
                    "temperature": temperature
                }
            }

            # Add structured output if schema provided
            if response_schema:
                payload["generationConfig"]["responseMimeType"] = "application/json"
                payload["generationConfig"]["responseSchema"] = response_schema

            url = f"{GEMINI_API_URL}/{model}:generateContent"

            async with httpx.AsyncClient(timeout=90.0) as client:
                response = await client.post(
                    url,
                    headers={"x-goog-api-key": self.api_key},
                    json=payload
                )
                response.raise_for_status()
                return response.json()

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error: {e.response.status_code} - {e.response.text}")
            raise GeminiError(f"API request failed: {str(e)}")
        except Exception as e:
            logger.error(f"Error calling Gemini: {str(e)}")
            raise GeminiError(f"Unexpected error: {str(e)}")

    def _extract_text(self, response: Dict[str, Any]) -> str:
        """Extract text from Gemini response"""
        try:
            candidates = response.get("candidates", [])
            if not candidates:
                raise GeminiError("No candidates in response")

            parts = candidates[0].get("content", {}).get("parts", [])
            if not parts:
                raise GeminiError("No parts in response")

            return parts[0].get("text", "").strip()
        except Exception as e:
            raise GeminiError(f"Failed to extract text: {e}")

    # ============================================================
    # PHASE 1 METHODS
    # ============================================================

    async def smart_completion(
        self,
        system_instruction: str,
        user_prompt: str,
        temperature: float = 0.4,
        response_schema: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Smart model completion (Gemini 2.0 Flash).

        Use for complex reasoning:
        - Context blast generation
        - MEDDICC analysis
        - Next steps generation
        """
        logger.info("Generating smart completion")

        response = await self._generate_content(
            model="gemini-2.0-flash",
            system_instruction=system_instruction,
            user_prompt=user_prompt,
            temperature=temperature,
            response_schema=response_schema
        )

        return self._extract_text(response)

    async def fast_completion(
        self,
        system_instruction: str,
        user_prompt: str,
        temperature: float = 0.3,
        response_schema: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Fast model completion (Gemini 1.5 Flash).

        Use for quick tasks:
        - Summaries
        - Simple extractions
        - Short text generation
        """
        logger.info("Generating fast completion")

        response = await self._generate_content(
            model="gemini-1.5-flash",
            system_instruction=system_instruction,
            user_prompt=user_prompt,
            temperature=temperature,
            response_schema=response_schema
        )

        return self._extract_text(response)

    async def generate_context_blast(
        self,
        opportunity: Dict[str, Any],
        account_contacts: list,
        gong_calls: list,
        account_history: list,
        stage: str
    ) -> str:
        """
        Generate initial context blast for new opportunity.

        Returns markdown-formatted message for Slack.
        """
        logger.info(f"Generating context blast for stage: {stage}")

        system_instruction = """You are an expert sales assistant analyzing opportunity data.

Generate a comprehensive context blast that includes:
1. Account History (contacts, past opportunities)
2. Recent Activity (Gong calls summary, last 90 days)
3. Current MEDDICC Status (gaps for current stage)
4. Suggested Next Steps (3-5 specific actions)
5. Required Data (what's needed to move to next stage)

Format in clean markdown for Slack.
Keep it concise but actionable."""

        # Build context from data
        contacts_summary = "\n".join([
            f"- {c.get('Name')} ({c.get('Title')}) - {c.get('Email')}"
            for c in account_contacts[:5]
        ])

        gong_summary = "\n".join([
            f"- {call.get('date')}: {call.get('summary')}"
            for call in gong_calls[:5]
        ])

        history_summary = "\n".join([
            f"- {opp.get('Name')} ({opp.get('StageName')}) - ${opp.get('Amount', 0):,.0f}"
            for opp in account_history[:3]
        ])

        user_prompt = f"""
OPPORTUNITY:
- Name: {opportunity.get('Name')}
- Account: {opportunity.get('Account', {}).get('Name')}
- Stage: {stage}
- Amount: ${opportunity.get('Amount', 0):,.0f}
- Close Date: {opportunity.get('CloseDate')}

CONTACTS:
{contacts_summary if contacts_summary else 'No contacts found'}

RECENT GONG CALLS:
{gong_summary if gong_summary else 'No recent calls'}

PAST OPPORTUNITIES:
{history_summary if history_summary else 'No past opportunities'}

Generate context blast for this opportunity.
"""

        return await self.smart_completion(
            system_instruction=system_instruction,
            user_prompt=user_prompt,
            temperature=0.5
        )

    async def analyze_meddicc_gaps(
        self,
        opportunity: Dict[str, Any],
        meddicc_fields: Dict[str, Any],
        stage: str
    ) -> Dict[str, Any]:
        """
        Analyze MEDDICC gaps for current stage.

        Returns structured gap analysis with priorities.
        """
        logger.info(f"Analyzing MEDDICC gaps for stage: {stage}")

        system_instruction = f"""You are a MEDDICC sales methodology expert.

Analyze the current MEDDICC fields for a {stage} stage opportunity and identify:
1. What's missing or incomplete
2. What's needed to advance to next stage
3. Priority order (Critical, Important, Nice-to-have)

Return structured JSON."""

        user_prompt = f"""
OPPORTUNITY STAGE: {stage}

CURRENT MEDDICC STATUS:
- Metrics: {meddicc_fields.get('metrics', 'Not filled')}
- Economic Buyer: {meddicc_fields.get('economic_buyer', 'Not filled')}
- Decision Criteria: {meddicc_fields.get('decision_criteria', 'Not filled')}
- Decision Process: {meddicc_fields.get('decision_process', 'Not filled')}
- Identify Pain: {meddicc_fields.get('identify_pain', 'Not filled')}
- Champion: {meddicc_fields.get('champion', 'Not filled')}
- Competition: {meddicc_fields.get('competition', 'Not filled')}

Analyze gaps and provide recommendations.
"""

        response_schema = {
            "type": "object",
            "properties": {
                "critical_gaps": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Must-have items to advance"
                },
                "important_gaps": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Should-have items"
                },
                "nice_to_have": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional items"
                },
                "summary": {
                    "type": "string",
                    "description": "One-sentence overall assessment"
                }
            },
            "required": ["critical_gaps", "important_gaps", "summary"]
        }

        result = await self.smart_completion(
            system_instruction=system_instruction,
            user_prompt=user_prompt,
            temperature=0.3,
            response_schema=response_schema
        )

        import json
        return json.loads(result)

    async def generate_next_steps(
        self,
        opportunity: Dict[str, Any],
        gong_calls: list,
        meddicc_gaps: Dict[str, Any],
        stage: str
    ) -> list:
        """
        Generate prioritized next steps based on context.

        Returns list of 3-5 specific actionable steps.
        """
        logger.info(f"Generating next steps for stage: {stage}")

        system_instruction = """You are a sales strategist generating next steps.

Based on opportunity context, Gong call insights, and MEDDICC gaps, generate 3-5 specific, actionable next steps.

Each step should be:
- Concrete and specific
- Prioritized by impact
- Tied to advancing the deal

Format as a numbered list."""

        recent_calls = "\n".join([
            f"- {call.get('summary')}"
            for call in gong_calls[:3]
        ])

        user_prompt = f"""
OPPORTUNITY: {opportunity.get('Name')}
STAGE: {stage}

RECENT ACTIVITY:
{recent_calls if recent_calls else 'No recent activity'}

MEDDICC GAPS:
Critical: {', '.join(meddicc_gaps.get('critical_gaps', []))}
Important: {', '.join(meddicc_gaps.get('important_gaps', []))}

Generate 3-5 prioritized next steps to advance this deal.
"""

        result = await self.smart_completion(
            system_instruction=system_instruction,
            user_prompt=user_prompt,
            temperature=0.4
        )

        # Parse numbered list into array
        steps = [
            line.strip()
            for line in result.split("\n")
            if line.strip() and line.strip()[0].isdigit()
        ]

        return steps[:5]  # Cap at 5 steps

    async def analyze_slack_conversation(
        self,
        messages: list,
        opportunity: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze Slack channel conversation for stage changes.

        Extracts:
        - Decisions made
        - Blockers mentioned
        - Action items
        - Concerns raised
        """
        logger.info("Analyzing Slack conversation")

        system_instruction = """You are a sales conversation analyst.

Read Slack messages and extract:
1. Key decisions made
2. Blockers/concerns mentioned
3. Action items discussed
4. Overall sentiment

Return structured JSON."""

        # Format messages
        conversation = "\n\n".join([
            f"[{msg.get('user')}] {msg.get('text')}"
            for msg in messages[-50:]  # Last 50 messages
        ])

        user_prompt = f"""
OPPORTUNITY: {opportunity.get('Name')}

SLACK CONVERSATION:
{conversation}

Analyze this conversation and extract key insights.
"""

        response_schema = {
            "type": "object",
            "properties": {
                "decisions": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Key decisions made"
                },
                "blockers": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Blockers or concerns"
                },
                "action_items": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Action items discussed"
                },
                "sentiment": {
                    "type": "string",
                    "enum": ["positive", "neutral", "negative"],
                    "description": "Overall sentiment"
                }
            },
            "required": ["decisions", "blockers", "action_items", "sentiment"]
        }

        result = await self.fast_completion(
            system_instruction=system_instruction,
            user_prompt=user_prompt,
            temperature=0.3,
            response_schema=response_schema
        )

        import json
        return json.loads(result)

    async def generate_update(
        self,
        context: Dict[str, Any]
    ) -> str:
        """
        Generate AI-powered update message for Slack based on opportunity context.

        Takes comprehensive context (opportunity data, Gong calls, Slack history)
        and generates intelligent insights and recommendations.

        Returns: Plain text insights to be formatted into Slack blocks
        """
        logger.info(f"Generating update for opportunity: {context.get('opportunity', {}).get('name')}")

        # Get stage-specific guidance from sales guide
        current_stage = context.get('opportunity', {}).get('stage')
        stage_guide = None
        if current_stage:
            stage_guide = sales_stage_extractor.get_stage_guide(current_stage)
            if stage_guide:
                logger.info(f"Loaded stage guide for '{current_stage}'")

        # Build system instruction with stage-specific guidance
        system_instruction = """You are an expert sales assistant analyzing opportunity updates.

Your task is to provide actionable insights based on:
- Current opportunity state and MEDDICC scores
- Recent Gong call data and customer conversations
- Previous Slack channel discussions
- Changes in opportunity fields
- Sales stage requirements and best practices

Generate a concise analysis covering:
1. Key Changes: What changed and why it matters
2. Deal Health: Current status and risks
3. Stage Assessment: Compare current data against stage requirements (entry/exit conditions, required fields)
4. Red Flags: Any concerns, blockers, or missing critical information
5. Next Steps: 2-3 specific recommended actions based on stage requirements

IMPORTANT FORMATTING RULES (Slack mrkdwn format):
- Use *text* (single asterisks) for bold
- Use _text_ (underscores) for italic
- Use bullet points with simple dashes (-)
- Use numbered lists (1., 2., 3.)
- DO NOT use **double asterisks** - they won't render
- Keep formatting simple and clean

Be specific, data-driven, and actionable. Focus on what the sales rep should do next."""

        # Add stage guide to system instruction if available
        if stage_guide:
            system_instruction += f"""

---

SALES STAGE GUIDE FOR CURRENT STAGE:

{stage_guide}

Use this guide to assess:
- Are entry conditions met?
- Are required fields populated?
- Are there any red flags present?
- What next-step actions are recommended?
- Is the opportunity ready to exit this stage?
"""

        # Build user prompt from context
        opp = context.get('opportunity', {})
        gong = context.get('gong', {})
        slack = context.get('slack_context', {})

        # Get current date for relative date calculations
        today = datetime.utcnow().strftime('%Y-%m-%d')

        user_prompt = f"""
TODAY'S DATE: {today}
(Use this to calculate if dates are near, far, or overdue)

EVENT TYPE: {context.get('event_type', 'unknown')}

OPPORTUNITY DETAILS:
- Name: {opp.get('name') or 'Unknown'}
- Account: {opp.get('account') or 'Unknown'}
- Stage: {opp.get('stage') or 'Unknown'}
- Amount: ${(opp.get('amount') or 0):,.0f}
- Close Date: {opp.get('close_date') or 'Not set'}
- Probability: {(opp.get('probability') or 0)}%

MEDDICC SCORES:
- Overall: {opp.get('meddicc_score') or 'Not scored'}
- Champion: {opp.get('champion_score') or 'N/A'}
- Metrics: {opp.get('metrics_score') or 'N/A'}
- Decision Criteria: {opp.get('decision_criteria_score') or 'N/A'}

PAIN & VALUE:
- Customer Pain: {opp.get('customer_pain') or 'Not documented'}
- Why Torq: {opp.get('why_torq') or 'Not documented'}
- Why Now: {opp.get('why_now') or 'Not documented'}

POC STATUS:
- Status: {opp.get('poc_status') or 'N/A'}
- Summary: {opp.get('poc_summary') or 'N/A'}

COMPETITION:
- Competitor: {opp.get('competitor') or 'None identified'}
- Competitive Notes: {opp.get('competitive') or 'N/A'}

BLOCKERS:
- Potential Blockers: {opp.get('potential_blockers') or 'None identified'}

GONG INSIGHTS:
{gong.get('summary', 'No Gong call data available') if gong else 'No Gong call data available'}

SLACK ACTIVITY:
- Messages: {slack.get('message_count', 0)}
- Recent Discussion: {slack.get('recent_discussion', 'No recent activity')}

Generate actionable insights and recommendations for this opportunity update.
"""

        result = await self.smart_completion(
            system_instruction=system_instruction,
            user_prompt=user_prompt,
            temperature=0.6
        )

        # Convert standard markdown to Slack mrkdwn format
        # **bold** → *bold* (Slack uses single asterisks)
        # __italic__ → _italic_ (Slack uses single underscores)
        result = result.replace('**', '*')
        result = result.replace('__', '_')

        return result


# Singleton instance
gemini_service = GeminiService()

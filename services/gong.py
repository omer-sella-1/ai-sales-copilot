"""
Gong Service for Closer Bot

Phase 1 methods:
- Get call by ID
- Get calls by IDs (batch)
- Get AI data (brief, key points)
"""

import httpx
import base64
import logging
from typing import Dict, Any, List, Optional
from config import config

logger = logging.getLogger(__name__)


class GongService:
    """Gong API client for Closer Bot Phase 1"""

    def __init__(self):
        self.base_url = config.GONG_BASE_URL
        self.access_key = config.GONG_ACCESS_KEY
        self.access_key_secret = config.GONG_ACCESS_KEY_SECRET

        if not self.base_url or not self.access_key or not self.access_key_secret:
            raise ValueError("Missing Gong configuration")

        # Create Basic Auth header
        credentials = f"{self.access_key}:{self.access_key_secret}"
        encoded = base64.b64encode(credentials.encode()).decode()
        self.auth_header = f"Basic {encoded}"

    async def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make authenticated request to Gong API"""
        url = f"{self.base_url}{endpoint}"

        headers = {
            "Authorization": self.auth_header,
            "Content-Type": "application/json"
        }

        async with httpx.AsyncClient() as client:
            response = await client.request(
                method,
                url,
                headers=headers,
                timeout=30.0,
                **kwargs
            )

            if response.status_code != 200:
                error_text = response.text
                logger.error(f"Gong API error ({response.status_code}): {error_text}")
                raise Exception(f"Gong API failed: {error_text}")

            return response.json()

    # ============================================================
    # PHASE 1 METHODS
    # ============================================================

    async def get_call_by_id(self, call_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a single call by ID with AI data.

        Returns call metadata + Gong AI summary (brief, key points).
        """
        logger.info(f"Fetching call: {call_id}")

        payload = {
            "filter": {
                "callIds": [call_id]
            },
            "contentSelector": {
                "exposedFields": {
                    "parties": True,
                    "metaData": True,
                    "content": {
                        "brief": True,
                        "keyPoints": True
                    }
                }
            }
        }

        try:
            result = await self._request("POST", "/v2/calls/extensive", json=payload)
            calls = result.get("calls", [])

            if not calls:
                logger.warning(f"Call not found: {call_id}")
                return None

            call = calls[0]
            logger.info(f"✓ Found call: {call_id}")
            return call
        except Exception as e:
            logger.error(f"Failed to fetch call: {e}")
            return None

    async def get_calls_by_ids(self, call_ids: List[str]) -> List[Dict[str, Any]]:
        """
        Get multiple calls by IDs (batch fetch).

        Fast retrieval using Salesforce-first pattern.
        Returns calls with AI summaries (brief, key points).
        """
        if not call_ids:
            logger.info("No call IDs provided")
            return []

        logger.info(f"Fetching {len(call_ids)} calls by ID")

        payload = {
            "filter": {
                "callIds": call_ids
            },
            "contentSelector": {
                "exposedFields": {
                    "parties": True,
                    "metaData": True,
                    "content": {
                        "brief": True,
                        "keyPoints": True
                    }
                }
            }
        }

        try:
            result = await self._request("POST", "/v2/calls/extensive", json=payload)
            calls = result.get("calls", [])
            logger.info(f"✓ Retrieved {len(calls)} calls with AI content")
            return calls
        except Exception as e:
            logger.error(f"Failed to fetch calls: {e}")
            return []

    async def get_call_metadata(self, call_id: str) -> Optional[Dict[str, Any]]:
        """
        Get call metadata only (no AI content).

        Faster if you just need participants, date, duration.
        """
        logger.info(f"Fetching call metadata: {call_id}")

        payload = {
            "filter": {
                "callIds": [call_id]
            },
            "contentSelector": {
                "exposedFields": {
                    "parties": True,
                    "metaData": True
                }
            }
        }

        try:
            result = await self._request("POST", "/v2/calls/extensive", json=payload)
            calls = result.get("calls", [])

            if not calls:
                return None

            call = calls[0]
            metadata = call.get("metaData", {})

            return {
                "call_id": metadata.get("id"),
                "title": metadata.get("title"),
                "started": metadata.get("started"),
                "duration": metadata.get("duration"),
                "direction": metadata.get("direction"),
                "url": metadata.get("url"),
                "parties": call.get("parties", [])
            }
        except Exception as e:
            logger.error(f"Failed to fetch call metadata: {e}")
            return None

    async def get_call_ai_data(self, call_id: str) -> Optional[Dict[str, Any]]:
        """
        Get AI-generated data for a call.

        Returns Gong's AI summary (brief) and key points.
        Use this for context blast generation.
        """
        logger.info(f"Fetching AI data for call: {call_id}")

        call = await self.get_call_by_id(call_id)
        if not call:
            return None

        content = call.get("content", {})

        return {
            "call_id": call_id,
            "brief": content.get("brief", ""),
            "key_points": [kp.get("text", "") for kp in content.get("keyPoints", [])],
        }

    async def get_call_summary(self, call_id: str) -> Optional[Dict[str, Any]]:
        """
        Get call summary (alias for get_call_ai_data for compatibility).

        Returns AI-generated summary and key points.
        """
        return await self.get_call_ai_data(call_id)

    async def search_calls(
        self,
        account_name: Optional[str] = None,
        contact_names: Optional[List[str]] = None,
        opportunity_id: Optional[str] = None,
        from_date: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Search for calls by various filters.

        Args:
            account_name: Filter by account/company name
            contact_names: Filter by contact names
            opportunity_id: Filter by opportunity ID (if stored in Gong)
            from_date: ISO date string (e.g., "2024-01-01T00:00:00Z")
            limit: Max number of calls to return

        Returns:
            List of call objects with basic metadata
        """
        logger.info(
            f"Searching Gong calls: account={account_name}, "
            f"contacts={contact_names}, opp={opportunity_id}"
        )

        # Build filter
        filters = {}

        # Note: Gong's filter capabilities vary by API version
        # This is a basic implementation - adjust based on your Gong API access

        if from_date:
            filters["fromDateTime"] = from_date

        # Build the payload - include AI content (brief, keyPoints)
        payload = {
            "filter": filters,
            "contentSelector": {
                "exposedFields": {
                    "parties": True,
                    "metaData": True,
                    "content": {
                        "brief": True,      # Gong's AI-generated summary
                        "keyPoints": True   # Gong's AI-extracted key points
                    }
                }
            }
        }

        try:
            result = await self._request("POST", "/v2/calls", json=payload)
            calls = result.get("calls", [])

            # Filter by account name if provided (client-side filtering)
            if account_name and calls:
                filtered_calls = []
                account_name_lower = account_name.lower()

                for call in calls:
                    # Check if account name appears in call title or parties
                    metadata = call.get("metaData", {})
                    title = metadata.get("title", "").lower()

                    # Check title
                    if account_name_lower in title:
                        filtered_calls.append(call)
                        continue

                    # Check parties' email domains or company
                    parties = call.get("parties", [])
                    for party in parties:
                        email = party.get("emailAddress", "").lower()
                        if account_name_lower in email:
                            filtered_calls.append(call)
                            break

                calls = filtered_calls

            # Filter by contact names if provided
            if contact_names and calls:
                filtered_calls = []
                contact_names_lower = [name.lower() for name in contact_names]

                for call in calls:
                    parties = call.get("parties", [])
                    for party in parties:
                        party_name = party.get("name", "").lower()
                        if any(contact in party_name for contact in contact_names_lower):
                            filtered_calls.append(call)
                            break

                calls = filtered_calls

            # Limit results
            calls = calls[:limit]

            logger.info(f"✓ Found {len(calls)} matching calls")

            # Return format with AI content included
            formatted_calls = []
            for call in calls:
                metadata = call.get("metaData", {})
                content = call.get("content", {})

                if not metadata.get("id"):
                    continue

                # Extract AI content
                brief = content.get("brief", "")
                key_points_raw = content.get("keyPoints", [])
                key_points = [kp.get("text", "") for kp in key_points_raw if kp.get("text")]

                formatted_calls.append({
                    "id": metadata.get("id"),
                    "title": metadata.get("title", ""),
                    "date": metadata.get("started"),
                    "duration": metadata.get("duration"),
                    "url": metadata.get("url", ""),
                    "parties": call.get("parties", []),
                    # AI-generated content from Gong
                    "brief": brief,
                    "key_points": key_points
                })

            return formatted_calls

        except Exception as e:
            logger.error(f"Failed to search calls: {e}")
            return []

    def format_calls_for_context(
        self,
        calls: List[Dict[str, Any]],
        account_domain: str = None
    ) -> List[Dict[str, Any]]:
        """
        Format calls for context blast display.

        Converts Gong API response to clean timeline format.
        """
        timeline = []

        for call in calls:
            metadata = call.get("metaData", {})
            content = call.get("content", {})
            parties = call.get("parties", [])

            # Extract basic info
            call_id = metadata.get("id")
            title = metadata.get("title", "")
            date = metadata.get("started") or metadata.get("scheduled")
            duration = metadata.get("duration")
            url = metadata.get("url", "")

            # Extract AI content
            brief = content.get("brief", "")
            key_points = [kp.get("text", "") for kp in content.get("keyPoints", [])]

            # Create 1-2 sentence summary
            if brief:
                sentences = brief.split(". ")
                summary = ". ".join(sentences[:2])
                if not summary.endswith("."):
                    summary += "."
            else:
                summary = title if title else "Call discussion"

            # Extract participants
            participants = []
            customer_contacts = []

            for party in parties:
                name = party.get("name", "Unknown")
                email = party.get("emailAddress", "")
                party_title = party.get("title", "")

                # Identify customer if domain provided
                is_customer = account_domain and email and account_domain.lower() in email.lower()

                if is_customer:
                    participant_label = f"{name} (Customer)"
                    if party_title:
                        participant_label += f" - {party_title}"
                    participants.append(participant_label)
                    customer_contacts.append({
                        "name": name,
                        "email": email,
                        "title": party_title
                    })
                else:
                    participants.append(name)

            timeline.append({
                "date": date,
                "type": "call",
                "platform": "gong",
                "title": title,
                "summary": summary,
                "participants": participants,
                "customer_contacts": customer_contacts,
                "details": {
                    "call_id": call_id,
                    "duration_seconds": duration,
                    "recording_url": url,
                    "full_brief": brief,
                    "key_points": key_points
                }
            })

        # Sort by date (newest first)
        timeline.sort(key=lambda x: x["date"] if x["date"] else "", reverse=True)

        return timeline


# Singleton instance
gong_service = GongService()

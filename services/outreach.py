"""
Outreach API client for sequence deployment

Creates sequences in Outreach with:
- Sequence container
- 10 sequence steps (step 1 manual, rest auto)
- 10 email templates with proper paragraph spacing
- Template-to-step links
- Auto-activation of templates

OAuth 2.0 Authentication:
- Manages access tokens (2 hour expiry)
- Automatic token refresh (14 day refresh token)
- Token persistence to file

Process:
1. POST /api/v2/sequences - Create sequence container
2. POST /api/v2/sequenceSteps (x10) - Create steps with RELATIVE intervals (in SECONDS!)
3. POST /api/v2/templates (x10) - Create standalone templates with proper HTML spacing
4. POST /api/v2/sequenceTemplates (x10) - Link templates to steps (isReply=true for threading)
5. POST /api/v2/sequenceTemplates/{id}/actions/activate (x10) - Activate templates

CRITICAL: interval attribute is in SECONDS (not minutes, despite what docs say!)
"""

import httpx
import os
import json
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from pathlib import Path
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger(__name__)

OUTREACH_API_URL = "https://api.outreach.io/api/v2"
OUTREACH_OAUTH_URL = "https://api.outreach.io/oauth/token"
TOKEN_STORAGE_FILE = Path(__file__).parent.parent / ".outreach_tokens.json"


class OutreachError(Exception):
    """Base exception for Outreach API errors"""
    pass


def convert_to_html(body: str) -> str:
    """
    Convert plain text email body to HTML with proper paragraph spacing

    Args:
        body: Plain text with \\n\\n separating paragraphs

    Returns:
        HTML string with <p> tags and proper spacing

    Example:
        Input: "Hi John,\\n\\nHow are you?\\n\\nBest"
        Output: "<p style='margin-bottom: 16px;'>Hi John,</p><p style='margin-bottom: 16px;'>How are you?</p><p>Best</p>"
    """
    # Split on double newlines to get paragraphs
    paragraphs = body.split('\n\n')

    # Filter out empty paragraphs
    paragraphs = [p.strip() for p in paragraphs if p.strip()]

    # Wrap each paragraph in <p> tags with spacing (except last one)
    html_parts = []
    for i, para in enumerate(paragraphs):
        if i < len(paragraphs) - 1:
            # Add margin to all but last paragraph
            html_parts.append(f"<p style='margin-bottom: 16px;'>{para}</p>")
        else:
            # Last paragraph no margin
            html_parts.append(f"<p>{para}</p>")

    return ''.join(html_parts)


class OutreachClient:
    """
    Client for Outreach API operations with OAuth 2.0 token management

    Handles:
    - Token storage and retrieval
    - Automatic token refresh (2-hour expiry)
    - OAuth authorization code exchange
    """

    def __init__(self):
        # Load OAuth credentials from environment
        self.client_id = os.getenv("OUTREACH_OATH_APP_ID")  # Note: OATH typo in .env
        self.client_secret = os.getenv("OUTREACH_APPLICATION_SECRET")
        self.redirect_uri = "https://localhost"  # Must match OAuth app config

        if not self.client_id or not self.client_secret:
            logger.warning("Outreach OAuth credentials not configured")

        # Token storage - try environment variables first (production), then file (local dev)
        self.access_token: Optional[str] = os.getenv("OUTREACH_ACCESS_TOKEN")
        self.refresh_token: Optional[str] = os.getenv("OUTREACH_REFRESH_TOKEN")

        # Parse token expiry from environment
        env_expires_at = os.getenv("OUTREACH_TOKEN_EXPIRES_AT")
        if env_expires_at:
            try:
                self.token_expires_at = datetime.fromisoformat(env_expires_at)
                logger.info("Loaded Outreach tokens from environment variables")
            except Exception as e:
                logger.warning(f"Failed to parse OUTREACH_TOKEN_EXPIRES_AT: {e}")
                # Set to expired so it refreshes immediately
                self.token_expires_at = datetime.now() - timedelta(hours=1)
        else:
            self.token_expires_at = None

        # User ID cache
        self.user_id: Optional[int] = None

        # If tokens not in environment, load from file (local dev)
        if not self.access_token or not self.refresh_token:
            self._load_tokens()

    def _load_tokens(self):
        """Load tokens from storage file (fallback for local development)"""
        if TOKEN_STORAGE_FILE.exists():
            try:
                with open(TOKEN_STORAGE_FILE, 'r') as f:
                    data = json.load(f)
                    self.access_token = data.get("access_token")
                    self.refresh_token = data.get("refresh_token")

                    # Parse expiry datetime
                    expires_str = data.get("expires_at")
                    if expires_str:
                        self.token_expires_at = datetime.fromisoformat(expires_str)

                    logger.info("Loaded Outreach tokens from storage file")
            except Exception as e:
                logger.error(f"Failed to load tokens from file: {e}")

    def _save_tokens(self):
        """Save tokens to storage file"""
        try:
            data = {
                "access_token": self.access_token,
                "refresh_token": self.refresh_token,
                "expires_at": self.token_expires_at.isoformat() if self.token_expires_at else None
            }

            with open(TOKEN_STORAGE_FILE, 'w') as f:
                json.dump(data, f, indent=2)

            logger.info("Saved Outreach tokens to storage")
        except Exception as e:
            logger.error(f"Failed to save tokens: {e}")

    def _is_token_expired(self) -> bool:
        """Check if access token is expired or will expire soon (5 min buffer)"""
        if not self.token_expires_at:
            return True

        # Add 5-minute buffer to refresh before actual expiry
        buffer = timedelta(minutes=5)
        return datetime.now() >= (self.token_expires_at - buffer)

    async def _refresh_access_token(self):
        """Refresh the access token using refresh token"""
        if not self.refresh_token:
            raise OutreachError("No refresh token available. Please complete OAuth authorization first.")

        logger.info("Refreshing Outreach access token...")

        async with httpx.AsyncClient() as client:
            response = await client.post(
                OUTREACH_OAUTH_URL,
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "grant_type": "refresh_token",
                    "refresh_token": self.refresh_token
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )

            if response.status_code != 200:
                logger.error(f"Token refresh failed: {response.status_code} - {response.text}")
                raise OutreachError(f"Failed to refresh token: {response.status_code}")

            token_data = response.json()

            # Update tokens
            self.access_token = token_data["access_token"]
            self.refresh_token = token_data.get("refresh_token", self.refresh_token)

            # Calculate expiry (expires_in is in seconds)
            expires_in = token_data.get("expires_in", 7200)  # Default 2 hours
            self.token_expires_at = datetime.now() + timedelta(seconds=expires_in)

            # Save to file
            self._save_tokens()

            logger.info(f"Token refreshed successfully. Expires at: {self.token_expires_at}")

    async def ensure_valid_token(self):
        """Ensure we have a valid access token, refreshing if necessary"""
        if not self.access_token or self._is_token_expired():
            await self._refresh_access_token()

    async def exchange_code_for_token(self, authorization_code: str):
        """
        Exchange authorization code for access and refresh tokens

        This is the initial OAuth flow. Call this once with the code
        from the authorization callback.

        Args:
            authorization_code: Code from OAuth callback URL
        """
        logger.info("Exchanging authorization code for tokens...")
        logger.info(f"Using client_id: {self.client_id}")
        logger.info(f"Using redirect_uri: {self.redirect_uri}")
        logger.info(f"Authorization code: {authorization_code[:10]}...")

        # Prepare data - httpx will URL-encode automatically
        token_data_request = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "redirect_uri": self.redirect_uri,
            "grant_type": "authorization_code",
            "code": authorization_code
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                OUTREACH_OAUTH_URL,
                data=token_data_request,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )

            if response.status_code != 200:
                logger.error(f"Token exchange failed: {response.status_code} - {response.text}")
                raise OutreachError(f"Failed to exchange code for token: {response.status_code}")

            token_data = response.json()

            # Store tokens
            self.access_token = token_data["access_token"]
            self.refresh_token = token_data["refresh_token"]

            # Calculate expiry
            expires_in = token_data.get("expires_in", 7200)
            self.token_expires_at = datetime.now() + timedelta(seconds=expires_in)

            # Save to file
            self._save_tokens()

            logger.info(f"Tokens obtained successfully. Expires at: {self.token_expires_at}")
            return token_data

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(httpx.HTTPStatusError),
        reraise=True
    )
    async def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Outreach API with retry logic

        Automatically ensures valid OAuth token before request.
        """
        # Ensure we have a valid token
        await self.ensure_valid_token()

        url = f"{OUTREACH_API_URL}/{endpoint}"

        # Build headers with current access token
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/vnd.api+json"
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(
                method=method,
                url=url,
                headers=headers,
                json=data
            )

            # Log request/response for debugging
            logger.info(f"{method} {url} -> {response.status_code}")

            # Raise for 4xx/5xx errors (triggers retry for 5xx)
            if response.status_code >= 400:
                logger.error(f"Outreach API error {response.status_code}: {response.text}")
                response.raise_for_status()

            return response.json()

    async def _get_current_user_id(self) -> int:
        """Get the current authenticated user's ID (cached)"""
        # Return cached ID if available
        if self.user_id:
            return self.user_id

        # Ensure we have a valid token
        await self.ensure_valid_token()

        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/vnd.api+json"
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get current user from /users endpoint
            response = await client.get(
                f"{OUTREACH_API_URL}/users",
                headers=headers,
                params={"page[limit]": 1}  # Get just one user
            )

            if response.status_code == 200:
                data = response.json()
                if data.get("data") and len(data["data"]) > 0:
                    user_id = int(data["data"][0]["id"])
                    self.user_id = user_id  # Cache it
                    logger.info(f"Current user ID: {user_id}")
                    return user_id

            # Log the error for debugging
            logger.error(f"Failed to get user ID: {response.status_code} - {response.text}")
            raise OutreachError(f"Failed to get current user ID: {response.status_code}")

    async def get_prospects_by_domain(
        self,
        domain: str,
        limit: int = 100
    ) -> List[int]:
        """
        Get prospect IDs for a specific company domain.

        Args:
            domain: Company domain (e.g., "cisco.com")
            limit: Maximum number of prospects to return

        Returns:
            List of prospect IDs
        """
        logger.info(f"Searching Outreach prospects for domain: {domain}")

        try:
            # Ensure valid token
            await self.ensure_valid_token()

            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/vnd.api+json"
            }

            # Search prospects by email domain
            # Outreach doesn't have direct domain filter, so we search by email pattern
            params = {
                "filter[emails]": f"*@{domain}",
                "page[size]": limit
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{OUTREACH_API_URL}/prospects",
                    headers=headers,
                    params=params
                )

                if response.status_code != 200:
                    logger.error(f"Outreach prospects API error: {response.status_code} - {response.text}")
                    return []

                data = response.json()
                prospects = data.get("data", [])
                prospect_ids = [p["id"] for p in prospects]

                logger.info(f"✓ Found {len(prospect_ids)} prospects for domain: {domain}")
                return prospect_ids

        except Exception as e:
            logger.error(f"Failed to get prospects for domain: {e}")
            logger.exception(e)
            return []

    async def get_calls_by_prospects(
        self,
        prospect_ids: List[int],
        months_back: int = 6
    ) -> List[Dict[str, Any]]:
        """
        Get calls for specific prospect IDs.

        Batches requests to avoid overwhelming the API.

        Args:
            prospect_ids: List of prospect IDs
            months_back: How far back to search (default 6 months)

        Returns:
            List of call records
        """
        from datetime import datetime, timedelta

        if not prospect_ids:
            return []

        logger.info(f"Fetching calls for {len(prospect_ids)} prospects")

        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months_back * 30)

        try:
            # Ensure valid token
            await self.ensure_valid_token()

            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/vnd.api+json"
            }

            all_calls = []

            # Batch prospects to avoid too many API calls
            # Process up to 10 prospects at a time
            batch_size = 10
            for i in range(0, min(len(prospect_ids), 50), batch_size):  # Max 50 prospects
                batch = prospect_ids[i:i + batch_size]

                for prospect_id in batch:
                    params = {
                        "filter[prospect][id]": prospect_id,
                        "filter[createdAt][gte]": start_date.isoformat(),
                        "filter[createdAt][lte]": end_date.isoformat(),
                        "page[size]": 20,
                        "sort": "-createdAt"
                    }

                    async with httpx.AsyncClient(timeout=30.0) as client:
                        response = await client.get(
                            f"{OUTREACH_API_URL}/calls",
                            headers=headers,
                            params=params
                        )

                        if response.status_code == 200:
                            data = response.json()
                            calls = data.get("data", [])
                            all_calls.extend(calls)

            logger.info(f"✓ Found {len(all_calls)} calls for {len(prospect_ids)} prospects")
            return all_calls

        except Exception as e:
            logger.error(f"Failed to get calls for prospects: {e}")
            logger.exception(e)
            return []

    async def get_calls_by_domain(
        self,
        domain: str,
        months_back: int = 6
    ) -> List[Dict[str, Any]]:
        """
        Retrieve call data from Outreach for a specific domain.

        Uses efficient 2-step approach:
        1. Get all prospects at the domain
        2. Get calls for those specific prospects

        Args:
            domain: Company domain to search for
            months_back: How far back to search (default 6 months)

        Returns:
            List of call records with participants and details
        """
        logger.info(f"Searching Outreach calls for domain: {domain} (2-step approach)")

        # Step 1: Get prospects by domain
        prospect_ids = await self.get_prospects_by_domain(domain, limit=50)

        if not prospect_ids:
            logger.info(f"No prospects found for domain: {domain}")
            return []

        # Step 2: Get calls for those prospects
        calls = await self.get_calls_by_prospects(prospect_ids, months_back=months_back)

        logger.info(f"✓ Found {len(calls)} Outreach calls for domain: {domain}")
        return calls

    async def analyze_calls_for_domain(self, domain: str) -> Dict[str, Any]:
        """
        Analyze Outreach call data for a domain.

        This is the main method called by Node B (internal_communications).

        Args:
            domain: Company domain

        Returns:
            Dictionary with call timeline
        """
        logger.info(f"=== Starting Outreach analysis for: {domain} ===")

        calls = await self.get_calls_by_domain(domain)

        if not calls:
            logger.info(f"No Outreach calls found for domain: {domain}")
            return {
                "calls_found": False,
                "total_calls": 0,
                "timeline": []
            }

        # Build timeline from calls
        timeline = []
        for call in calls:
            attributes = call.get("attributes", {})

            # Extract call data
            call_id = call.get("id")
            created_at = attributes.get("createdAt")
            note = attributes.get("note", "")
            outcome = attributes.get("outcome", "")
            direction = attributes.get("direction", "")
            duration = attributes.get("duration")  # in seconds

            # Build timeline entry
            timeline.append({
                "date": created_at,
                "type": "call",
                "platform": "outreach",
                "summary": note if note else f"{outcome} call",
                "details": {
                    "call_id": call_id,
                    "outcome": outcome,
                    "direction": direction,
                    "duration_seconds": duration
                }
            })

        # Sort by date (most recent first)
        timeline.sort(key=lambda x: x["date"] if x["date"] else "", reverse=True)

        logger.info(f"=== Completed Outreach analysis for: {domain} ===")

        return {
            "calls_found": True,
            "total_calls": len(calls),
            "timeline": timeline,
            "most_recent_call": timeline[0]["date"] if timeline else None
        }

    async def create_sequence(
        self,
        sequence_name: str,
        emails: List[Dict[str, Any]],
        prospect_name: str
    ) -> Dict[str, Any]:
        """
        Create a full sequence in Outreach with templates

        This creates:
        1. Sequence container (public, interval-based)
        2. 10 sequence steps (first manual, rest automatic)
        3. 10 email templates (linked to steps)

        SAFETY FEATURES:
        - Sequences start in PAUSED state (Outreach API default)
        - First email is MANUAL (requires manual review and send)
        - Emails 2-10 are automatic (send on schedule after first is sent)
        - Must manually activate sequence in Outreach UI
        - No prospects are added automatically

        Args:
            sequence_name: Name for the sequence (e.g., "Sarah Chen - PG Tuesday 2026-01-08")
            emails: List of 10 email dicts with:
                - subject: Email subject line
                - body: Email body (plain text with \\n\\n for paragraphs)
                - day_to_send: Day offset (0, 3, 6, 9, etc.)
                - step_number: 1-10
            prospect_name: Prospect's name (for sequence naming)

        Returns:
            Dict with:
            - sequence_id: Outreach sequence ID
            - sequence_url: URL to view in Outreach

        Raises:
            OutreachError: If creation fails
        """
        # Check if we have OAuth credentials
        if not self.client_id or not self.client_secret:
            logger.warning("Outreach OAuth not configured - returning stub data")
            return {
                "sequence_id": "stub_sequence_123",
                "sequence_url": "https://web.outreach.io/sequences/stub_123/overview",
                "status": "stub_created"
            }

        # Check if we have tokens
        if not self.access_token:
            raise OutreachError(
                "No access token available. Please run the OAuth authorization flow first. "
                "Run: python backend/scripts/authorize_outreach.py"
            )

        try:
            # Step 1: Create sequence container
            logger.info(f"Creating Outreach sequence: {sequence_name}")

            # Create sequence with full attributes
            # Outreach will automatically set owner and creator to the authenticated user
            sequence_data = {
                "data": {
                    "type": "sequence",
                    "attributes": {
                        "name": sequence_name,
                        "description": "Hyper-personalized sequence generated by PG Tuesdays automation",
                        "sequenceType": "interval",
                        "shareType": "private",
                        "tags": ["hyper_pg_tuesday", "ready_to_activate"]
                    }
                }
            }

            sequence_response = await self._make_request("POST", "sequences", sequence_data)
            sequence_id = sequence_response["data"]["id"]
            logger.info(f"Created sequence: {sequence_id}")

            # Step 2: Create sequence steps (ALL IN PARALLEL for speed)
            import asyncio

            # Prepare all step data first
            step_requests = []
            previous_day = 0

            for email in emails:
                # Calculate RELATIVE interval (days from previous step, not from start!)
                current_day = email["day_to_send"]
                relative_days = current_day - previous_day
                interval_seconds = relative_days * 24 * 60 * 60  # API expects SECONDS (not minutes!)
                previous_day = current_day

                # SAFETY: First step is manual, rest are automatic REPLIES (same thread)
                if email["step_number"] == 1:
                    step_type = "manual_email"
                else:
                    step_type = "auto_email"  # Will set as reply below

                step_data = {
                    "data": {
                        "type": "sequenceStep",
                        "attributes": {
                            "interval": interval_seconds,  # API expects SECONDS (docs are wrong!)
                            "order": email["step_number"],
                            "stepType": step_type
                        },
                        "relationships": {
                            "sequence": {
                                "data": {
                                    "type": "sequence",
                                    "id": sequence_id
                                }
                            }
                        }
                    }
                }

                step_requests.append((email["step_number"], step_type, step_data))

            # Create all steps in parallel
            logger.info(f"Creating {len(step_requests)} sequence steps in parallel...")
            step_responses = await asyncio.gather(*[
                self._make_request("POST", "sequenceSteps", req[2])
                for req in step_requests
            ])

            # Extract step IDs in order
            step_ids = [resp["data"]["id"] for resp in step_responses]
            for i, (step_num, step_type, _) in enumerate(step_requests):
                logger.info(f"Created step {step_num} ({step_type}): {step_ids[i]}")

            # Step 3: Create email templates (ALL IN PARALLEL)
            # Note: bodyText is a private attribute and cannot be written
            logger.info(f"Creating {len(emails)} templates in parallel...")

            template_requests = []
            for email in emails:
                # Convert plain text body to HTML
                body_html = convert_to_html(email["body"])

                template_data = {
                    "data": {
                        "type": "template",
                        "attributes": {
                            "subject": email["subject"],
                            "bodyHtml": body_html
                        }
                    }
                }

                template_requests.append((email["step_number"], template_data))

            # Create all templates in parallel
            template_responses = await asyncio.gather(*[
                self._make_request("POST", "templates", req[1])
                for req in template_requests
            ])

            template_ids = [resp["data"]["id"] for resp in template_responses]
            for i, (step_num, _) in enumerate(template_requests):
                logger.info(f"Created template {step_num}: {template_ids[i]}")

            # Step 4: Create sequenceTemplate links (ALL IN PARALLEL)
            logger.info(f"Linking {len(emails)} templates to steps in parallel...")

            link_requests = []
            for i, email in enumerate(emails):
                # Steps 2+ should be replies (same thread)
                is_reply = email["step_number"] > 1

                sequence_template_data = {
                    "data": {
                        "type": "sequenceTemplate",
                        "attributes": {
                            "isReply": is_reply
                        },
                        "relationships": {
                            "sequenceStep": {
                                "data": {
                                    "type": "sequenceStep",
                                    "id": step_ids[i]
                                }
                            },
                            "template": {
                                "data": {
                                    "type": "template",
                                    "id": template_ids[i]
                                }
                            }
                        }
                    }
                }

                link_requests.append((email["step_number"], sequence_template_data))

            # Create all links in parallel
            link_responses = await asyncio.gather(*[
                self._make_request("POST", "sequenceTemplates", req[1])
                for req in link_requests
            ])

            sequence_template_ids = [resp["data"]["id"] for resp in link_responses]
            for i, (step_num, _) in enumerate(link_requests):
                logger.info(f"Linked template to step {step_num}")

            # Step 5: Activate all sequenceTemplates (ALL IN PARALLEL)
            logger.info(f"Activating {len(sequence_template_ids)} templates in parallel...")

            await asyncio.gather(*[
                self._make_request("POST", f"sequenceTemplates/{seq_template_id}/actions/activate", {})
                for seq_template_id in sequence_template_ids
            ])

            logger.info(f"Activated all {len(sequence_template_ids)} templates")

            # Success!
            sequence_url = f"https://web.outreach.io/sequences/{sequence_id}/overview"
            logger.info(f"Successfully created sequence: {sequence_url}")

            return {
                "sequence_id": str(sequence_id),  # Convert to string for Pydantic validation
                "sequence_url": sequence_url
            }

        except httpx.HTTPStatusError as e:
            logger.error(f"Outreach API HTTP error: {e.response.status_code} - {e.response.text}")
            raise OutreachError(f"Failed to create sequence: {e.response.status_code} error")

        except Exception as e:
            logger.error(f"Unexpected error creating sequence: {str(e)}")
            raise OutreachError(f"Failed to create sequence: {str(e)}")


# Global instance
_outreach_client: Optional[OutreachClient] = None


def get_outreach_client() -> OutreachClient:
    """Get or create global Outreach client instance"""
    global _outreach_client
    if _outreach_client is None:
        _outreach_client = OutreachClient()
    return _outreach_client

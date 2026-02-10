"""
Salesforce Service for Closer Bot

Phase 1 methods:
- Get opportunity details
- Get account contacts
- Get opportunity history
- Get Gong call IDs
"""

import httpx
import json
import os
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from config import config

logger = logging.getLogger(__name__)

TOKEN_FILE = ".salesforce_tokens.json"


class SalesforceService:
    """Salesforce API client for Closer Bot Phase 1"""

    def __init__(self):
        self.consumer_key = config.SALESFORCE_CONSUMER_KEY
        self.consumer_secret = config.SALESFORCE_CONSUMER_SECRET
        self.sandbox = config.SALESFORCE_SANDBOX

        if self.sandbox:
            self.token_url = "https://test.salesforce.com/services/oauth2/token"
        else:
            self.token_url = "https://login.salesforce.com/services/oauth2/token"

        self.access_token: Optional[str] = None
        self.instance_url: Optional[str] = None
        self.refresh_token: Optional[str] = None

        if not self.consumer_key or not self.consumer_secret:
            raise ValueError("Missing Salesforce configuration")

        self._load_tokens()

    def _load_tokens(self):
        """Load tokens from file"""
        if not os.path.exists(TOKEN_FILE):
            logger.warning(f"No token file found at {TOKEN_FILE}")
            return

        try:
            with open(TOKEN_FILE, "r") as f:
                tokens = json.load(f)
            self.access_token = tokens.get("access_token")
            self.instance_url = tokens.get("instance_url")
            self.refresh_token = tokens.get("refresh_token")
            logger.info(f"✓ Loaded Salesforce tokens")
        except Exception as e:
            logger.error(f"Failed to load tokens: {e}")

    def _save_tokens(self, tokens: dict):
        """Save updated tokens"""
        try:
            with open(TOKEN_FILE, "w") as f:
                json.dump(tokens, f, indent=2)
            logger.info("✓ Saved updated tokens")
        except Exception as e:
            logger.error(f"Failed to save tokens: {e}")

    async def _refresh_access_token(self):
        """Refresh access token"""
        if not self.refresh_token:
            raise Exception("No refresh token available")

        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.token_url,
                data={
                    "grant_type": "refresh_token",
                    "client_id": self.consumer_key,
                    "client_secret": self.consumer_secret,
                    "refresh_token": self.refresh_token,
                }
            )

            if response.status_code != 200:
                raise Exception(f"Token refresh failed: {response.json()}")

            data = response.json()
            self.access_token = data["access_token"]
            self.instance_url = data.get("instance_url", self.instance_url)

            self._save_tokens({
                "access_token": self.access_token,
                "instance_url": self.instance_url,
                "refresh_token": self.refresh_token,
            })

    async def _query(self, soql: str) -> Dict[str, Any]:
        """Execute SOQL query with auto-refresh"""
        if not self.access_token or not self.instance_url:
            raise Exception("Not authenticated")

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.instance_url}/services/data/v60.0/query",
                params={"q": soql},
                headers={"Authorization": f"Bearer {self.access_token}"}
            )

            # Auto-refresh on 401
            if response.status_code == 401:
                await self._refresh_access_token()
                response = await client.get(
                    f"{self.instance_url}/services/data/v60.0/query",
                    params={"q": soql},
                    headers={"Authorization": f"Bearer {self.access_token}"}
                )

            if response.status_code != 200:
                raise Exception(f"Query failed: {response.json()}")

            return response.json()

    # ============================================================
    # PHASE 1 METHODS
    # ============================================================

    async def get_opportunity(self, opp_id: str) -> Optional[Dict[str, Any]]:
        """
        Get opportunity details by ID.

        Returns all fields needed for context blast:
        - Basic info (Name, Amount, CloseDate, Stage)
        - Account details
        - Owner information
        - MEDDICC fields
        """
        logger.info(f"Fetching opportunity: {opp_id}")

        soql = f"""
            SELECT
                Id,
                Name,
                AccountId,
                Account.Name,
                Account.Website,
                Account.Industry,
                StageName,
                Amount,
                CloseDate,
                CreatedDate,
                LastModifiedDate,
                Description,
                OwnerId,
                Owner.Name,
                Owner.Email,
                Owner.ManagerId,
                Owner.Manager.Name,
                Owner.Manager.Email,
                IsClosed,
                IsWon,
                Probability,
                NextStep,
                Type,
                LeadSource,
                ForecastCategory,
                Metrics_Score__c,
                Economic_Buyer__c,
                Decision_Criteria__c,
                Decision_Process__c,
                Identified_Pain__c,
                Champion__c,
                Competitor__c
            FROM Opportunity
            WHERE Id = '{opp_id}'
            LIMIT 1
        """

        try:
            result = await self._query(soql)
            if result["totalSize"] == 0:
                logger.warning(f"Opportunity not found: {opp_id}")
                return None

            opp = result["records"][0]
            logger.info(f"✓ Found opportunity: {opp['Name']}")
            return opp
        except Exception as e:
            logger.error(f"Failed to fetch opportunity: {e}")
            return None

    async def get_account_contacts(self, account_id: str) -> List[Dict[str, Any]]:
        """
        Get all contacts for an account.

        Returns contact details for relationship timeline.
        """
        logger.info(f"Fetching contacts for account: {account_id}")

        soql = f"""
            SELECT
                Id,
                Name,
                Title,
                Email,
                Phone,
                Department,
                Level__c,
                Role,
                CreatedDate,
                LastModifiedDate
            FROM Contact
            WHERE AccountId = '{account_id}'
            ORDER BY CreatedDate DESC
        """

        try:
            result = await self._query(soql)
            contacts = result["records"]
            logger.info(f"✓ Found {len(contacts)} contacts")
            return contacts
        except Exception as e:
            logger.error(f"Failed to fetch contacts: {e}")
            return []

    async def get_account_opportunities(self, account_id: str) -> List[Dict[str, Any]]:
        """
        Get all opportunities for an account (for history context).

        Returns past opportunities to understand relationship history.
        """
        logger.info(f"Fetching opportunities for account: {account_id}")

        soql = f"""
            SELECT
                Id,
                Name,
                StageName,
                Amount,
                CloseDate,
                IsClosed,
                IsWon,
                CreatedDate,
                Type
            FROM Opportunity
            WHERE AccountId = '{account_id}'
            ORDER BY CreatedDate DESC
        """

        try:
            result = await self._query(soql)
            opportunities = result["records"]
            logger.info(f"✓ Found {len(opportunities)} opportunities")
            return opportunities
        except Exception as e:
            logger.error(f"Failed to fetch opportunities: {e}")
            return []

    async def get_gong_call_ids(self, account_id: str) -> List[str]:
        """
        Get Gong Call IDs for an account from Salesforce.

        The Gong for Salesforce integration uses a junction table (Gong__Related_Account__c)
        to link accounts to Gong calls (Gong__Gong_Call__c).

        Key Gong objects:
        - Gong__Gong_Call__c: Main conversation object
        - Gong__Related_Account__c: Junction table linking accounts to calls
        - Gong__Gong_Interaction__c: Relationship field on junction table

        Args:
            account_id: Salesforce Account ID

        Returns:
            List of Gong Call IDs (e.g., ["123456789", "987654321"])
        """
        logger.info(f"Fetching Gong Call IDs from Salesforce for account: {account_id}")

        call_ids = []

        # Query junction table to get all Gong calls for this account
        try:
            soql = f"""
                SELECT
                    Gong__Gong_Interaction__r.Id,
                    Gong__Gong_Interaction__r.Name,
                    Gong__Gong_Interaction__r.Gong__Call_ID__c,
                    Gong__Gong_Interaction__r.Gong__Call_Start__c,
                    Gong__Gong_Interaction__r.Gong__Call_Duration_sec__c,
                    Gong__Gong_Interaction__r.Gong__View_call__c
                FROM Gong__Related_Account__c
                WHERE Gong__Related_Entity_ID__c = '{account_id}'
                ORDER BY Gong__Gong_Interaction__r.Gong__Call_Start__c DESC
                LIMIT 100
            """
            result = await self._query(soql)

            if result["totalSize"] > 0:
                for record in result["records"]:
                    interaction = record.get("Gong__Gong_Interaction__r", {})
                    call_id = interaction.get("Gong__Call_ID__c")
                    if call_id:
                        call_ids.append(str(call_id))

                logger.info(f"✓ Found {len(call_ids)} Gong calls via junction table")
                return call_ids

        except Exception as e:
            logger.error(f"Gong__Related_Account__c query failed: {e}")
            logger.exception(e)

        logger.info("No Gong Call IDs found in Salesforce")
        return []

    async def get_opportunity_owner_and_manager(self, opp_id: str) -> Dict[str, Any]:
        """
        Get owner and manager info for Slack channel invites.

        Returns:
        {
            "owner": {"id": "...", "name": "...", "email": "..."},
            "manager": {"id": "...", "name": "...", "email": "..."}
        }
        """
        logger.info(f"Fetching owner/manager for opportunity: {opp_id}")

        soql = f"""
            SELECT
                OwnerId,
                Owner.Name,
                Owner.Email,
                Owner.ManagerId,
                Owner.Manager.Name,
                Owner.Manager.Email
            FROM Opportunity
            WHERE Id = '{opp_id}'
            LIMIT 1
        """

        try:
            result = await self._query(soql)
            if result["totalSize"] == 0:
                return {}

            opp = result["records"][0]

            return {
                "owner": {
                    "id": opp.get("OwnerId"),
                    "name": opp.get("Owner", {}).get("Name"),
                    "email": opp.get("Owner", {}).get("Email"),
                },
                "manager": {
                    "id": opp.get("Owner", {}).get("ManagerId"),
                    "name": opp.get("Owner", {}).get("Manager", {}).get("Name"),
                    "email": opp.get("Owner", {}).get("Manager", {}).get("Email"),
                }
            }
        except Exception as e:
            logger.error(f"Failed to fetch owner/manager: {e}")
            return {}

    async def get_meddicc_fields(self, opp_id: str) -> Dict[str, Any]:
        """
        Get MEDDICC field values for gap analysis.

        Adjust field names to match your Salesforce org.
        """
        logger.info(f"Fetching MEDDICC fields for opportunity: {opp_id}")

        soql = f"""
            SELECT
                Metrics_Score__c,
                Economic_Buyer__c,
                Decision_Criteria__c,
                Decision_Process__c,
                Identified_Pain__c,
                Champion__c,
                Competitor__c
            FROM Opportunity
            WHERE Id = '{opp_id}'
            LIMIT 1
        """

        try:
            result = await self._query(soql)
            if result["totalSize"] == 0:
                return {}

            opp = result["records"][0]

            return {
                "metrics": opp.get("Metrics_Score__c"),
                "economic_buyer": opp.get("Economic_Buyer__c"),
                "decision_criteria": opp.get("Decision_Criteria__c"),
                "decision_process": opp.get("Decision_Process__c"),
                "identify_pain": opp.get("Identified_Pain__c"),
                "champion": opp.get("Champion__c"),
                "competition": opp.get("Competitor__c"),
            }
        except Exception as e:
            logger.error(f"Failed to fetch MEDDICC fields: {e}")
            return {}


# Singleton instance
salesforce_service = SalesforceService()

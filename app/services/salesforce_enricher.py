"""
Salesforce Data Enricher
Fetches additional data from Salesforce if webhook doesn't contain all needed fields
"""
import logging
from typing import Dict, Any
from sqlalchemy.orm import Session

from services.salesforce import SalesforceService

logger = logging.getLogger(__name__)


class SalesforceEnricher:
    """
    Enriches webhook data with additional Salesforce fields if needed
    """

    # Critical fields we need for building good updates
    CRITICAL_FIELDS = {
        'Id',
        'Name',
        'AccountId',
        'StageName',
        'Amount',
        'CloseDate',
        'Type',
        'Probability',
        'NextStep',
        'Description',

        # Account info (if available)
        'Account.Name',

        # Key people
        'Owner.Name',
        'Champion__c',
        'Economic_Buyer__c',

        # MEDDICC scores and fields
        'MEDDICC_Score__c',
        'Champion_Score__c',
        'Competition_Score__c',
        'Decision_Criteria__c',
        'Decision_Process__c',
        'Decision_Process_Score__c',
        'Metrics_Score__c',
        'Identified_Pain__c',

        # Key dates
        'CreatedDate',
        'LastModifiedDate',
        'LastStageChangeDate',

        # Pain/Value
        'Customer_Pain__c',
        'Why_Torq__c',
        'Why_Now__c',

        # Competition
        'Competitor__c',
        'Competitive__c',
        'Competition_Score__c',

        # POC
        'POC_Status__c',
        'POC_Summary__c',

        # Next steps
        'Next_Step_History_1__c',
        'Potential_Blockers__c',

        # Gong
        'Gong__Gong_Count__c',
    }

    def __init__(self, db: Session):
        self.db = db
        self.salesforce = SalesforceService()

    async def enrich_if_needed(
        self,
        opportunity: Dict[str, Any],
        event_type: str
    ) -> Dict[str, Any]:
        """
        Check if we have all critical fields, fetch from Salesforce if needed

        Args:
            opportunity: Opportunity data from webhook
            event_type: Type of webhook event

        Returns:
            Enriched opportunity data
        """
        opportunity_id = opportunity.get('Id')

        if not opportunity_id:
            logger.error("Cannot enrich: missing opportunity ID")
            return opportunity

        # Check if we're missing critical fields
        missing_fields = self._get_missing_fields(opportunity)

        if not missing_fields:
            logger.info(
                f"All critical fields present in webhook for {opportunity_id}, "
                f"no enrichment needed"
            )
            return opportunity

        logger.info(
            f"Missing {len(missing_fields)} critical fields for {opportunity_id}, "
            f"fetching from Salesforce: {list(missing_fields)[:5]}..."
        )

        try:
            # Fetch full opportunity from Salesforce
            sf_opportunity = await self.salesforce.get_opportunity(opportunity_id)

            if not sf_opportunity:
                logger.warning(
                    f"Could not fetch opportunity {opportunity_id} from Salesforce"
                )
                return opportunity

            # Merge webhook data with Salesforce data (webhook takes precedence)
            enriched = {**sf_opportunity, **opportunity}

            logger.info(
                f"Enriched opportunity {opportunity_id} with "
                f"{len(sf_opportunity.keys())} fields from Salesforce"
            )

            return enriched

        except Exception as e:
            logger.error(
                f"Error enriching opportunity {opportunity_id}: {e}",
                exc_info=True
            )
            # Return original data if enrichment fails
            return opportunity

    def _get_missing_fields(self, opportunity: Dict[str, Any]) -> set:
        """
        Identify which critical fields are missing from opportunity data

        Args:
            opportunity: Opportunity data to check

        Returns:
            Set of missing field names
        """
        missing = set()

        for field in self.CRITICAL_FIELDS:
            # Handle nested fields like "Account.Name"
            if '.' in field:
                parts = field.split('.')
                value = opportunity
                for part in parts:
                    if isinstance(value, dict):
                        value = value.get(part)
                    else:
                        value = None
                        break

                if value is None:
                    missing.add(field)
            else:
                # Simple field
                if field not in opportunity or opportunity[field] is None:
                    missing.add(field)

        return missing

    async def fetch_related_data(
        self,
        opportunity: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Fetch related data (Account, Contacts, etc.) for the opportunity

        Returns dict with related data:
        {
            'account': {...},
            'contacts': [...],
            'tasks': [...],
            ...
        }
        """
        opportunity_id = opportunity.get('Id')
        account_id = opportunity.get('AccountId')

        related_data = {}

        try:
            # Fetch Account if we have AccountId
            if account_id:
                account = await self.salesforce.get_account(account_id)
                if account:
                    related_data['account'] = account

            # Fetch related Contacts
            # (Champion, Economic Buyer, etc.)
            contacts = await self.salesforce.get_opportunity_contacts(opportunity_id)
            if contacts:
                related_data['contacts'] = contacts

            # Fetch recent Tasks/Activities
            tasks = await self.salesforce.get_opportunity_tasks(opportunity_id)
            if tasks:
                related_data['tasks'] = tasks

            return related_data

        except Exception as e:
            logger.error(f"Error fetching related data: {e}", exc_info=True)
            return related_data

"""
Cognism API client for contact enrichment

Provides two-step contact enrichment:
1. Search by LinkedIn URL to get redeemId
2. Redeem contact to get full data including email, phone, company info
"""

import httpx
import os
import logging
from typing import Optional, Dict, Any, List
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger(__name__)

COGNISM_CONTACT_API_URL = "https://app.cognism.com/api/search/contact"
COGNISM_ACCOUNT_API_URL = "https://app.cognism.com/api/search/account"
COGNISM_JOBS_API_URL = "https://app.cognism.com/api/search/job"

# Title keywords that indicate non-primary roles (advisor, consultant, club membership, etc.)
TITLE_BLACKLIST = [
    "member",
    "advisor",
    "adviser",
    "consultant",
    "investor",
    "board member",
    "contributing member",
    "advisory board",
    "mentor",
    "angel investor",
]

# Title keywords that suggest side/secondary roles (but not complete blacklist)
# These get negative scoring but aren't completely filtered out
SECONDARY_ROLE_KEYWORDS = [
    "co-chair",
    "chair",
    "summit",
    "conference",
    "fellow",
    "contributor",
    "speaker",
    "instructor",
]


class CognismError(Exception):
    """Base exception for Cognism API errors"""
    pass


class CognismClient:
    """Client for Cognism API operations"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("COGNISM_API_KEY")
        if not self.api_key:
            raise ValueError("COGNISM_API_KEY environment variable is required")

        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def _is_title_blacklisted(self, title: str) -> bool:
        """
        Check if a job title contains blacklisted keywords

        Args:
            title: Job title to check

        Returns:
            True if title contains blacklisted keywords
        """
        if not title:
            return False

        title_lower = title.lower()
        return any(keyword in title_lower for keyword in TITLE_BLACKLIST)

    def _has_secondary_role_keywords(self, title: str) -> bool:
        """
        Check if a job title contains secondary role keywords
        (conference roles, fellowships, etc.)

        Args:
            title: Job title to check

        Returns:
            True if title contains secondary role keywords
        """
        if not title:
            return False

        title_lower = title.lower()
        return any(keyword in title_lower for keyword in SECONDARY_ROLE_KEYWORDS)

    def _score_result(self, result: Dict[str, Any]) -> int:
        """
        Score a search result based on multiple signals

        Scoring criteria:
        - Has email: +5 points (strong signal of active role)
        - Has job function: +2 points
        - Has mobile phone: +1 point
        - Secondary role keywords (co-chair, summit, etc.): -3 points
        - Blacklisted title: -100 points (should be filtered before scoring)

        Args:
            result: Search result dict

        Returns:
            Integer score (higher is better)
        """
        score = 0
        title = result.get("jobTitle", "")

        # Blacklisted titles get massive negative score (shouldn't reach here but safety check)
        if self._is_title_blacklisted(title):
            score -= 100

        # Has email is a strong signal of active employment
        if result.get("hasEmail", False):
            score += 5

        # Has job function indicates real employment
        if result.get("hasJobFunction", False):
            score += 2

        # Has mobile phone is another signal
        if result.get("hasMobilePhoneNumbers", False):
            score += 1

        # Secondary role keywords (conference roles, fellowships, etc.)
        if self._has_secondary_role_keywords(title):
            score -= 3

        return score

    def _rank_search_results(self, results: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """
        Rank search results to pick the most relevant profile using scoring

        Strategy:
        1. Filter out results with blacklisted titles (Member, Advisor, etc.)
        2. Score each result based on multiple signals:
           - Has email (+5) - strong indicator of active role
           - Has job function (+2)
           - Has mobile phone (+1)
           - Secondary role keywords like "Co-Chair", "Summit" (-3)
        3. Sort by score (descending) and pick the highest
        4. If all filtered out, fall back to first result

        Args:
            results: List of search results from Cognism

        Returns:
            Best result dict, or None if no results
        """
        if not results:
            return None

        logger.info(f"Ranking {len(results)} search results:")

        # Filter out blacklisted titles
        non_blacklisted = [
            r for r in results
            if not self._is_title_blacklisted(r.get("jobTitle", ""))
        ]

        if not non_blacklisted:
            logger.warning("All results have blacklisted titles, falling back to first result")
            return results[0]

        logger.info(f"After filtering blacklisted titles: {len(non_blacklisted)} results remain")

        # Score each result
        scored_results = []
        for result in non_blacklisted:
            score = self._score_result(result)
            scored_results.append((score, result))

            title = result.get("jobTitle", "")
            company = result.get("account", {}).get("name", "")
            has_email = result.get("hasEmail", False)
            has_job_func = result.get("hasJobFunction", False)
            has_phone = result.get("hasMobilePhoneNumbers", False)
            is_secondary = self._has_secondary_role_keywords(title)

            logger.info(
                f"  {title} at {company} → Score: {score} "
                f"(email:{has_email}, job_func:{has_job_func}, phone:{has_phone}, secondary:{is_secondary})"
            )

        # Sort by score (descending) and pick the best
        scored_results.sort(key=lambda x: x[0], reverse=True)
        selected = scored_results[0][1]
        selected_score = scored_results[0][0]

        logger.info(
            f"🎯 Selected: {selected.get('jobTitle')} at {selected.get('account', {}).get('name')} "
            f"(score: {selected_score})"
        )
        return selected

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(httpx.HTTPStatusError),
        reraise=True
    )
    async def search_by_linkedin(self, linkedin_url: str) -> Optional[str]:
        """
        Search for a contact by LinkedIn URL and return redeemId

        Args:
            linkedin_url: LinkedIn profile URL

        Returns:
            redeemId string if found, None otherwise

        Raises:
            CognismError: If API call fails
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{COGNISM_CONTACT_API_URL}/search",
                    headers=self.headers,
                    json={"linkedinUrl": linkedin_url}
                )
                response.raise_for_status()

                data = response.json()
                results = data.get("results", [])

                if not results:
                    logger.warning(f"No results found for LinkedIn URL: {linkedin_url}")
                    return None

                # Use smart ranking to pick the best result
                best_result = self._rank_search_results(results)
                if not best_result:
                    logger.warning(f"No suitable result after ranking for: {linkedin_url}")
                    return None

                redeem_id = best_result.get("redeemId")
                if not redeem_id:
                    logger.warning(f"No redeemId in selected result for: {linkedin_url}")
                    return None

                logger.info(f"Found redeemId for {linkedin_url}: {redeem_id}")
                return redeem_id

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error searching Cognism: {e.response.status_code} - {e.response.text}")
            raise CognismError(f"Failed to search LinkedIn profile: {str(e)}")
        except Exception as e:
            logger.error(f"Error searching Cognism: {str(e)}")
            raise CognismError(f"Unexpected error: {str(e)}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(httpx.HTTPStatusError),
        reraise=True
    )
    async def redeem_contact(self, redeem_id: str) -> Optional[Dict[str, Any]]:
        """
        Redeem a contact by redeemId to get full contact data

        Args:
            redeem_id: Redeem ID from search results

        Returns:
            Dict with contact data including:
            - fullName, jobTitle, email, phone
            - education, account (company), position info

        Raises:
            CognismError: If API call fails
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{COGNISM_CONTACT_API_URL}/redeem",
                    headers=self.headers,
                    json={"redeemIds": [redeem_id]}
                )
                response.raise_for_status()

                data = response.json()
                results = data.get("results", [])

                if not results:
                    logger.warning(f"No results from redeem for ID: {redeem_id}")
                    return None

                contact_data = results[0]
                logger.info(f"Redeemed contact: {contact_data.get('fullName', 'Unknown')}")
                return contact_data

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error redeeming contact: {e.response.status_code} - {e.response.text}")
            raise CognismError(f"Failed to redeem contact: {str(e)}")
        except Exception as e:
            logger.error(f"Error redeeming contact: {str(e)}")
            raise CognismError(f"Unexpected error: {str(e)}")

    async def enrich_from_linkedin(self, linkedin_url: str) -> Optional[Dict[str, Any]]:
        """
        Full enrichment flow: search + redeem

        Args:
            linkedin_url: LinkedIn profile URL

        Returns:
            Complete contact data or None if not found

        Raises:
            CognismError: If API calls fail
        """
        try:
            # Step 1: Search to get redeemId
            redeem_id = await self.search_by_linkedin(linkedin_url)
            if not redeem_id:
                return None

            # Step 2: Redeem to get full data
            contact_data = await self.redeem_contact(redeem_id)
            return contact_data

        except CognismError:
            raise
        except Exception as e:
            logger.error(f"Error in enrichment flow: {str(e)}")
            raise CognismError(f"Enrichment failed: {str(e)}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(httpx.HTTPStatusError),
        reraise=True
    )
    async def enrich_account_by_domain(self, domain: str) -> Optional[Dict[str, Any]]:
        """
        Enrich account data using domain (Node C - Company Intelligence)

        Two-step process:
        1. Enrich by domain to get account ID and match score
        2. Redeem account to get full data including hiring events and tech stack

        Args:
            domain: Company domain (e.g., "acme.com")

        Returns:
            Complete account data or None if not found

        Raises:
            CognismError: If API calls fail
        """
        try:
            logger.info(f"Enriching account by domain: {domain}")

            # Step 1: Account Enrich - Get account ID
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{COGNISM_ACCOUNT_API_URL}/enrich",
                    headers=self.headers,
                    json={"domain": domain}
                )
                response.raise_for_status()

                data = response.json()
                results = data.get("results", [])
                match_score = data.get("matchScore", 0)

                if not results:
                    logger.warning(f"No account found for domain: {domain}")
                    return None

                account_id = results[0].get("id")
                if not account_id:
                    logger.warning(f"No account ID in enrich response for: {domain}")
                    return None

                logger.info(f"Found account ID for {domain}: {account_id} (matchScore: {match_score})")

            # Step 2: Account Redeem - Get full data
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{COGNISM_ACCOUNT_API_URL}/redeem",
                    headers=self.headers,
                    json={"redeemIds": [account_id]}
                )
                response.raise_for_status()

                data = response.json()
                results = data.get("results", [])

                if not results:
                    logger.warning(f"No results from account redeem for ID: {account_id}")
                    return None

                account_data = results[0]
                logger.info(f"Redeemed account: {account_data.get('name', 'Unknown')}")
                return account_data

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error enriching account: {e.response.status_code} - {e.response.text}")
            raise CognismError(f"Failed to enrich account: {str(e)}")
        except Exception as e:
            logger.error(f"Error enriching account: {str(e)}")
            raise CognismError(f"Unexpected error: {str(e)}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(httpx.HTTPStatusError),
        reraise=True
    )
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(httpx.HTTPStatusError),
        reraise=True
    )
    async def search_people_by_email(self, email: str) -> List[Dict[str, Any]]:
        """
        Search for contacts by email address and return full contact data

        Two-step process:
        1. Search API to get redeemIds
        2. Redeem API to get full contact data

        Args:
            email: Email address to search for

        Returns:
            List of full contact data dictionaries (usually 0 or 1 result)
        """
        logger.info(f"Searching for contact by email: {email}")

        try:
            # Step 1: Enrich by email (correct endpoint per Cognism docs!)
            enrich_payload = {
                "email": email  # Simple format: just email address
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                # Enrich request (use /enrich endpoint, not /search!)
                enrich_response = await client.post(
                    f"{COGNISM_CONTACT_API_URL}/enrich",
                    headers=self.headers,
                    json=enrich_payload
                )

                if enrich_response.status_code == 404:
                    logger.info(f"Contact not found in Cognism for email: {email}")
                    return []

                enrich_response.raise_for_status()
                enrich_data = enrich_response.json()

                results = enrich_data.get("results", [])
                logger.info(f"Found {len(results)} contacts for email: {email}")

                if not results:
                    return []

                # Check if enrich returns full contact data or needs redemption
                # If results have 'redeemId' field, we need to redeem
                # If results already have 'fullName', 'jobTitle', etc., return directly
                first_result = results[0]

                if "redeemId" in first_result:
                    # Step 2: Extract redeemIds and redeem
                    contact_ids = [r.get("redeemId") for r in results if r.get("redeemId")]

                    if not contact_ids:
                        logger.warning(f"No redeemIds found for email: {email}")
                        return []

                    logger.info(f"Redeeming {len(contact_ids)} contact(s)...")

                    # Redeem contacts to get full data
                    redeem_response = await client.post(
                        f"{COGNISM_CONTACT_API_URL}/redeem",
                        headers=self.headers,
                        json={"redeemIds": contact_ids}
                    )
                    redeem_response.raise_for_status()
                    redeem_data = redeem_response.json()

                    contacts = redeem_data.get("results", [])
                    logger.info(f"Successfully redeemed {len(contacts)} contact(s) for {email}")

                    return contacts
                else:
                    # Enrich returned full contact data directly (no redemption needed)
                    logger.info(f"Successfully enriched {len(results)} contact(s) for {email}")

                    return results

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error searching by email: {e.response.status_code} - {e.response.text}")
            return []
        except Exception as e:
            logger.error(f"Error searching by email: {str(e)}")
            return []

    async def search_people_at_company(
        self,
        domain: str,
        job_title_keywords: Optional[List[str]] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search for people at a company and redeem them to get full contact data

        Two-step process:
        1. Search API to get redeemIds
        2. Redeem API to get full contact data

        Args:
            domain: Company domain (e.g., "cisco.com")
            job_title_keywords: Optional list of job title keywords to search for
                (e.g., ["CISO", "Security", "VP Security"])
            limit: Maximum number of contacts to return (default 10)

        Returns:
            List of full contact data dictionaries
        """
        logger.info(f"Searching for people at {domain} with titles: {job_title_keywords}")

        try:
            # Step 1: Search for contacts
            # Cognism API uses account.domains (array) and jobTitles (array)
            search_payload = {
                "account": {
                    "domains": [domain]
                }
            }
            if job_title_keywords:
                search_payload["jobTitles"] = job_title_keywords

            logger.info(f"Cognism search payload: {search_payload}")

            async with httpx.AsyncClient(timeout=30.0) as client:
                # Search request
                search_response = await client.post(
                    f"{COGNISM_CONTACT_API_URL}/search",
                    headers=self.headers,
                    json=search_payload
                )
                search_response.raise_for_status()
                search_data = search_response.json()

                results = search_data.get("results", [])
                logger.info(f"Found {len(results)} contacts in search")

                if not results:
                    return []

                # Limit results
                results = results[:limit]

                # Step 2: Extract redeemIds and redeem in batch (up to 20 at a time)
                redeem_ids = [r.get("redeemId") for r in results if r.get("redeemId")]

                if not redeem_ids:
                    logger.warning("No redeemIds found in search results")
                    return []

                logger.info(f"Redeeming {len(redeem_ids)} contacts")

                # Redeem contacts (API supports up to 20 at once)
                redeem_response = await client.post(
                    f"{COGNISM_CONTACT_API_URL}/redeem",
                    headers=self.headers,
                    json={"redeemIds": redeem_ids}
                )
                redeem_response.raise_for_status()
                redeem_data = redeem_response.json()

                contacts = redeem_data.get("results", [])
                logger.info(f"Successfully redeemed {len(contacts)} contacts at {domain}")

                return contacts

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error searching people: {e.response.status_code} - {e.response.text}")
            return []
        except Exception as e:
            logger.error(f"Error searching people: {str(e)}")
            return []

    def extract_persona_data(self, contact_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract and normalize persona data from Cognism response

        Args:
            contact_data: Raw contact data from Cognism

        Returns:
            Normalized persona dict with standardized fields including ALL positions
        """
        email_obj = contact_data.get("email", {})
        account = contact_data.get("account", {})
        education = contact_data.get("education", [])

        # Extract ALL positions from work history
        # Cognism returns work history in "previousAccounts" field
        previous_accounts = contact_data.get("previousAccounts", [])
        positions_list = []

        for prev in previous_accounts:
            positions_list.append({
                "title": prev.get("title", ""),
                "company": prev.get("name", ""),
                "start_date": prev.get("start", ""),
                "end_date": prev.get("end", ""),  # Empty if current position
                "is_current": not bool(prev.get("end")),
                "seniority": prev.get("seniority", ""),
                "job_function": prev.get("jobFunction", []),
                "management_level": prev.get("managementLevel", ""),
                "location": prev.get("location", [])
            })

        return {
            "full_name": contact_data.get("fullName", ""),
            "job_title": contact_data.get("jobTitle", ""),
            "email": email_obj.get("address") if email_obj else None,
            "phone": contact_data.get("mobilePhoneNumbers", [{}])[0].get("number") if contact_data.get("mobilePhoneNumbers") else None,
            "linkedin_url": contact_data.get("linkedinUrl", ""),

            # Current position
            "position_start_date": contact_data.get("positionStartDate", ""),

            # ALL positions (work history)
            "positions": positions_list,
            "total_positions": len(positions_list),

            # Education
            "education": [
                {
                    "school": edu.get("schoolName", ""),
                    "degree": edu.get("degree", "")
                }
                for edu in education[:2]  # Top 2 education entries
            ],

            # Company info
            "company_name": account.get("name", ""),
            "company_domain": account.get("domain", ""),
            "company_headcount": account.get("headcount"),
            "company_technologies": account.get("technologies", []),
            "company_description": account.get("description", "")
        }

    def extract_account_intelligence(self, account_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract and normalize company intelligence from Cognism account data

        Args:
            account_data: Raw account data from Cognism enrich + redeem

        Returns:
            Normalized company intelligence dict with:
            - Company profile (name, domain, headcount, tech stack)
            - Hiring intelligence (open roles by department/title)
            - Funding events
            - Office locations
        """
        # Extract hiring intelligence
        hiring_events = account_data.get("hiringEvent", [])
        hiring_by_department = {}
        hiring_by_title = {}
        security_hiring = []

        for event in hiring_events:
            dept = event.get("department", "Unknown")
            title = event.get("jobTitle", "Unknown")

            # Count by department
            hiring_by_department[dept] = hiring_by_department.get(dept, 0) + 1

            # Count by title
            hiring_by_title[title] = hiring_by_title.get(title, 0) + 1

            # Track security-related hiring with expanded keywords
            # Categories: Leadership, Operations, Tools, Functions, Compliance
            security_keywords = [
                # Core security terms
                "security", "cyber", "infosec", "ciso",
                # Security operations & teams
                "soc", "soar", "siem", "threat", "incident", "response",
                # Security functions
                "vulnerability", "penetration", "forensics", "detection", "edr",
                # Identity & access
                "iam", "identity", "access", "authorization", "authentication",
                # Compliance & risk
                "compliance", "grc", "risk", "audit"
            ]
            if any(keyword in title.lower() for keyword in security_keywords):
                security_hiring.append({
                    "title": title,
                    "department": dept,
                    "location": f"{event.get('city', '')}, {event.get('state', '')}".strip(", "),
                    "url": event.get("url", ""),
                    "date": event.get("jobDate", "")
                })

        # Extract funding events
        funding_events = account_data.get("fundingEvent", [])
        latest_funding = None
        if funding_events:
            # Sort by announced date (descending)
            sorted_funding = sorted(
                funding_events,
                key=lambda x: x.get("announcedOn", 0),
                reverse=True
            )
            if sorted_funding:
                latest = sorted_funding[0]
                latest_funding = {
                    "type": latest.get("fundingType", ""),
                    "series": latest.get("series", ""),
                    "amount_usd": latest.get("moneyRaisedUsd", 0),
                    "valuation_usd": latest.get("postMoneyValuationUsd", 0),
                    "investors": latest.get("investors", []),
                    "date": latest.get("announcedOn")
                }

        # Extract locations
        locations = account_data.get("location", [])
        hq_location = None
        for loc in locations:
            if loc.get("addressType") == "hq":
                hq_location = {
                    "city": loc.get("city", ""),
                    "state": loc.get("state", ""),
                    "country": loc.get("country", "")
                }
                break

        return {
            # Company Profile
            "name": account_data.get("name", ""),
            "id": account_data.get("id", ""),
            "domain": account_data.get("domain", ""),
            "headcount": account_data.get("headcount", 0),
            "founded": account_data.get("founded"),
            "industry": account_data.get("industry", []),
            "description": account_data.get("description", ""),
            "technologies": account_data.get("technologies", []),

            # Headquarters
            "hq_location": hq_location,
            "all_locations": locations,

            # Hiring Intelligence
            "total_open_roles": len(hiring_events),
            "hiring_by_department": hiring_by_department,
            "hiring_by_title": hiring_by_title,
            "security_hiring": security_hiring,
            "all_hiring_events": hiring_events[:10],  # Top 10 most recent

            # Funding
            "latest_funding": latest_funding,
            "total_funding_rounds": len(funding_events),

            # Additional Data
            "revenue": account_data.get("revenue"),
            "linkedin_url": account_data.get("linkedinUrl", ""),
            "website": account_data.get("website", "")
        }


# Global instance
_cognism_client: Optional[CognismClient] = None


def get_cognism_client() -> CognismClient:
    """Get or create global Cognism client instance"""
    global _cognism_client
    if _cognism_client is None:
        _cognism_client = CognismClient()
    return _cognism_client

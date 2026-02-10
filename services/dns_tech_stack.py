"""
DNS Tech Stack Detection Service

Extracts technology stack from DNS records using Gemini AI categorization.
Queries all DNS record types (MX, TXT, NS, A, AAAA, etc.) in parallel.
"""

import logging
import asyncio
import json
from typing import List, Dict
import dns.resolver
import dns.exception
from services.gemini import get_gemini_client

logger = logging.getLogger(__name__)


async def get_tech_stack_from_dns(domain: str) -> List[Dict[str, str]]:
    """
    Extract tech stack from DNS records using Gemini AI with categorization

    Queries ALL DNS record types in parallel and feeds complete data to Gemini.
    TXT records are especially valuable as they contain service verification strings.

    Args:
        domain: Company domain

    Returns:
        List of technology dicts with 'name' and 'category' keys
        Example: [{"name": "Google Workspace", "category": "Email & Collaboration"}]
    """
    try:
        # All record types to query (including CAA, DNSKEY, DS)
        record_types = ['A', 'AAAA', 'MX', 'TXT', 'NS', 'CNAME', 'SOA', 'SRV', 'CAA', 'DNSKEY', 'DS', 'PTR']

        async def query_record_type(record_type: str) -> tuple:
            """Query a specific DNS record type"""
            try:
                # Run DNS query in thread pool (dns.resolver is sync)
                loop = asyncio.get_event_loop()

                def _query():
                    # For CNAME, try www subdomain
                    query_domain = f"www.{domain}" if record_type == 'CNAME' else domain
                    records = dns.resolver.resolve(query_domain, record_type)
                    return [str(r) for r in records]

                records = await loop.run_in_executor(None, _query)
                logger.debug(f"[DNS] {domain} - {record_type}: {len(records)} records")
                return (record_type, records)

            except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.exception.Timeout, dns.resolver.NoNameservers) as e:
                logger.debug(f"[DNS] {domain} - {record_type}: Expected exception {type(e).__name__}")
                return (record_type, [])
            except Exception as e:
                logger.warning(f"[DNS] {domain} - {record_type}: Unexpected error: {type(e).__name__}: {e}")
                return (record_type, [])

        # Query all record types in parallel
        logger.debug(f"[DNS] {domain} - Starting parallel DNS queries for {len(record_types)} record types")
        results = await asyncio.gather(*[query_record_type(rt) for rt in record_types])

        # Build dns_data dict
        dns_data = dict(results)
        logger.debug(f"[DNS] {domain} - Query results: {[(rt, len(recs)) for rt, recs in dns_data.items() if len(recs) > 0]}")

        # Check if we got any data
        total_records = sum(len(records) for records in dns_data.values())

        if total_records == 0:
            logger.warning(f"[DNS] {domain} - No DNS records found (all queries returned empty)")
            return []

        logger.info(f"[DNS] {domain} - Collected {total_records} total DNS records")

        # Build comprehensive DNS summary (don't truncate!)
        dns_summary_parts = []

        for record_type, records in dns_data.items():
            if not records:
                continue

            # Special handling for TXT records (they're the goldmine!)
            if record_type == 'TXT':
                dns_summary_parts.append(f"\n{record_type} Records ({len(records)}):")
                for record in records:
                    dns_summary_parts.append(f"  - {record}")
            else:
                # For other types, show all records
                dns_summary_parts.append(f"\n{record_type} Records ({len(records)}):")
                for record in records[:10]:  # Show first 10
                    dns_summary_parts.append(f"  - {record}")
                if len(records) > 10:
                    dns_summary_parts.append(f"  ... and {len(records) - 10} more")

        dns_summary = "\n".join(dns_summary_parts)

        # Use Gemini to extract tech stack from DNS data
        gemini = get_gemini_client()

        prompt = f"""Analyze ALL DNS records for {domain} and extract a COMPREHENSIVE technology stack with categorization.

DNS RECORDS:
{dns_summary}

INSTRUCTIONS:
1. Extract ALL technologies, services, and tools you can identify
2. Pay special attention to TXT records - they contain verification codes that reveal services:
   - google-site-verification = Google products
   - MS= or microsoft = Microsoft products
   - _spf.google.com = Google Workspace
   - salesforce.com = Salesforce
   - zendesk.com = Zendesk
   - hubspot = HubSpot
   - slack-verification = Slack
   - zoom-verification = Zoom
   - notion, miro, cursor, openai, anthropic = Those specific tools
   - etc.

3. From MX records: identify email provider
4. From NS records: identify DNS provider
5. From A/AAAA records: identify hosting provider
6. From CAA records: identify certificate authorities
7. From SPF includes: identify email services

CATEGORIZE each technology into one of these categories:
- "Email & Collaboration" (email, calendar, video conferencing, messaging)
- "CRM" (customer relationship management, sales tools)
- "Marketing Automation" (email marketing, marketing platforms)
- "Customer Support" (helpdesk, ticketing, support tools)
- "Cloud Infrastructure" (hosting, cloud providers, CDN)
- "Security" (SSL/TLS certificates, security tools, authentication)
- "Analytics" (web analytics, business intelligence, tracking)
- "Development Tools" (CI/CD, version control, code tools)
- "Payment Processing" (payment gateways, billing)
- "Productivity" (project management, documentation, design)
- "Other" (anything that doesn't fit above)

NO LIMIT on number of technologies - include everything you find!"""

        # Define response schema for structured output
        response_schema = {
            "type": "object",
            "properties": {
                "technologies": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string", "description": "Technology name"},
                            "category": {"type": "string", "description": "Category from the list above"}
                        },
                        "required": ["name", "category"]
                    }
                }
            },
            "required": ["technologies"]
        }

        response = await gemini.generate_content(
            system_instruction="You are an expert at identifying technology stacks from DNS records. Extract ALL services and technologies with proper categorization.",
            user_prompt=prompt,
            temperature=0.2,
            response_schema=response_schema
        )

        content = response["candidates"][0]["content"]["parts"][0]["text"]

        # Parse JSON response
        tech_data = json.loads(content)
        tech_stack = tech_data.get("technologies", [])
        logger.info(f"Gemini extracted {len(tech_stack)} categorized technologies for {domain}")
        return tech_stack

    except Exception as e:
        logger.error(f"DNS tech stack extraction failed for {domain}: {str(e)}")
        return []

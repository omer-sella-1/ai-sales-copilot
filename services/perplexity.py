"""
Perplexity API client for company research

Uses Perplexity's Sonar Pro for deep research:
- Multi-step agentic flow (disambiguate → news → signals)
- Domain-aware search (Israeli vs international companies)
- Structured JSON output with citations
- Cyber/hiring focused intelligence
"""

import httpx
import os
import logging
from typing import Optional, Dict, Any, List
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger(__name__)

PERPLEXITY_API_URL = "https://api.perplexity.ai/chat/completions"


class PerplexityError(Exception):
    """Base exception for Perplexity API errors"""
    pass


class PerplexityClient:
    """Client for Perplexity API operations"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("PERPLEXITY_API_KEY")
        if not self.api_key:
            raise ValueError("PERPLEXITY_API_KEY environment variable is required")

        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(httpx.HTTPStatusError),
        reraise=True
    )
    async def query(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.2,
        return_citations: bool = True,
        search_recency_filter: str = "month",
        response_format: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query Perplexity API with messages

        Args:
            messages: List of message dicts with role and content
            temperature: Sampling temperature (0.0-1.0)
            return_citations: Whether to include source citations
            search_recency_filter: Time filter (day, week, month, year)

        Returns:
            Response dict with content and optional citations

        Raises:
            PerplexityError: If API call fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                payload = {
                    "model": "sonar-pro",
                    "messages": messages,
                    "temperature": temperature,
                    "return_citations": return_citations,
                    "search_recency_filter": search_recency_filter
                }

                # Add response_format if provided
                if response_format:
                    payload["response_format"] = response_format

                response = await client.post(
                    PERPLEXITY_API_URL,
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()
                return response.json()

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error querying Perplexity: {e.response.status_code} - {e.response.text}")
            raise PerplexityError(f"API request failed: {str(e)}")
        except Exception as e:
            logger.error(f"Error querying Perplexity: {str(e)}")
            raise PerplexityError(f"Unexpected error: {str(e)}")

    async def research_company_news(self, company_name: str, company_domain: str) -> Dict[str, Any]:
        """
        Research recent company news and developments

        Args:
            company_name: Company name
            company_domain: Company website domain

        Returns:
            Dict with:
            - content: Formatted news summary
            - citations: List of source URLs

        Raises:
            PerplexityError: If API call fails
        """
        system_prompt = """You are a business intelligence analyst. Extract factual news with dates and metrics in the specified JSON format."""

        user_prompt = f"""Find recent news about {company_name} - MUST have website domain {company_domain}.

CRITICAL SEARCH REQUIREMENTS:
1. The company MUST be at domain {company_domain} - verify this!
2. If {company_domain} ends with .co.il, search Israeli business news
3. If {company_domain} ends with .com, search international news
4. EXCLUDE any company with same name but different website
5. Search: site:{company_domain} OR "{company_name}" {company_domain}

Search their website {company_domain}, local business news (check domain country), press releases, and industry publications.

Look for (from last 3 months):
- Funding, acquisitions, partnerships, expansions
- Product launches, features, certifications
- Executive changes, hiring, team growth
- Financial results, revenue, performance
- Awards, customer wins, recognition
- Security incidents, compliance
- Store openings, geographic expansion
- Franchise deals, brand collaborations
- Any business developments or strategic moves

Return a JSON object with an array of news items. Include ALL relevant business news found.

If no information found, return empty array."""

        # JSON Schema for structured output
        news_schema = {
            "type": "json_schema",
            "json_schema": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "news_items": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "date": {"type": "string"},
                                    "headline": {"type": "string"},
                                    "description": {"type": "string"},
                                    "category": {"type": "string"},
                                    "metrics": {"type": "string"}
                                },
                                "required": ["headline", "description"]
                            }
                        }
                    },
                    "required": ["news_items"]
                }
            }
        }

        try:
            response = await self.query(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.2,
                return_citations=True,
                search_recency_filter="year",  # Broadened from "month" to "year"
                response_format=news_schema
            )

            content = response["choices"][0]["message"]["content"]
            citations = response.get("citations", [])

            # Parse JSON response
            import json
            try:
                news_data = json.loads(content)
                news_items = news_data.get("news_items", [])

                if not news_items:
                    formatted_content = "No significant recent updates found."
                else:
                    # Format news items nicely
                    formatted_lines = []

                    # Group by category
                    categories = {}
                    for item in news_items:
                        category = item.get("category", "General")
                        if category not in categories:
                            categories[category] = []
                        categories[category].append(item)

                    # Format each category
                    for category, items in categories.items():
                        formatted_lines.append(f"**{category}**\n")
                        for item in items:
                            date_str = f"[{item['date']}] " if item.get("date") else ""
                            headline = item["headline"]
                            description = item["description"]
                            metrics = f" — {item['metrics']}" if item.get("metrics") else ""

                            formatted_lines.append(f"• {date_str}**{headline}** — {description}{metrics}\n")

                        formatted_lines.append("")  # Blank line between categories

                    formatted_content = "\n".join(formatted_lines).strip()

            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                formatted_content = content

            logger.info(f"Researched company news for {company_name}: {len(news_items) if 'news_items' in locals() else 0} items, {len(citations)} sources")

            return {
                "content": formatted_content,
                "citations": citations
            }

        except PerplexityError:
            raise
        except Exception as e:
            logger.error(f"Error researching company news: {str(e)}")
            raise PerplexityError(f"Failed to research company: {str(e)}")

    async def research_hiring_activity(self, company_name: str) -> Dict[str, Any]:
        """
        Research company's recent hiring activity (simplified for speed)

        Args:
            company_name: Company name

        Returns:
            Dict with:
            - content: Brief hiring summary
            - citations: List of source URLs

        Raises:
            PerplexityError: If API call fails
        """
        system_prompt = """You are a recruitment analyst. Provide brief, factual hiring insights."""

        user_prompt = f"""Quick check: Is {company_name} currently hiring?

Look for:
1. Open roles on careers page
2. Recent hiring announcements

Return 1-2 sentences with key facts only.
Examples:
- "Hiring 5+ security engineers based on careers page"
- "No active hiring signals found"
- "Recently hired VP of Security (LinkedIn)"

Keep it brief and factual."""

        try:
            response = await self.query(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.2,
                return_citations=True,
                search_recency_filter="week"
            )

            content = response["choices"][0]["message"]["content"]
            citations = response.get("citations", [])

            logger.info(f"Researched hiring for {company_name}: {len(citations)} sources")

            return {
                "content": content,
                "citations": citations
            }

        except PerplexityError:
            raise
        except Exception as e:
            logger.error(f"Error researching hiring activity: {str(e)}")
            raise PerplexityError(f"Failed to research hiring: {str(e)}")

    async def deep_research_company(
        self,
        company_name: str,
        company_domain: str
    ) -> Dict[str, Any]:
        """
        Deep multi-step research matching Perplexity UI's Pro Search behavior

        3-step agentic flow:
        1. Disambiguate company + find identifiers (CISO, HQ, ticker, industry)
        2. Targeted business news (funding, expansion, partnerships)
        3. Deep dive on cyber/hiring signals

        Args:
            company_name: Company name
            company_domain: Company website domain

        Returns:
            Dict with:
            - content: Formatted markdown with all findings
            - citations: All source URLs from all steps
        """
        import json
        import asyncio

        all_citations = []

        # Detect domain country for localized search
        if company_domain.endswith('.co.il'):
            country = 'Israel'
            news_sources = 'Globes, Calcalist, TheMarker, TASE (Tel Aviv Stock Exchange)'
        elif company_domain.endswith('.co.uk'):
            country = 'UK'
            news_sources = 'Financial Times, Reuters UK, BBC Business'
        else:
            country = 'international'
            news_sources = 'TechCrunch, Bloomberg, Reuters, company blog'

        # STEP 1: Disambiguate and identify
        logger.info(f"Deep Research Step 1/3: Disambiguating {company_name}")

        step1_schema = {
            "type": "json_schema",
            "json_schema": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "official_domain": {"type": "string"},
                        "company_full_name": {"type": "string"},
                        "industry": {"type": "string"},
                        "hq_location": {"type": "string"},
                        "ciso_name": {"type": "string"},
                        "stock_ticker": {"type": "string"},
                        "parent_company": {"type": "string"},
                        "key_brands": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["official_domain", "company_full_name", "industry"]
                }
            }
        }

        step1_prompt = f"""Disambiguate and identify: {company_name} (hint: domain {company_domain})

Find:
1. Official website domain (verify {company_domain})
2. Full legal company name
3. Industry/sector
4. Headquarters location and country
5. CISO, CTO, or CSO name if publicly listed
6. Stock ticker if publicly traded (e.g., TASE ticker for Israeli companies)
7. Parent company or holding group if applicable
8. Key brands or subsidiary names

Search: site:{company_domain}, {country} business registries, LinkedIn company page, Crunchbase.

Return ONLY verified information. If domain {company_domain} doesn't match {company_name}, explain the correct match."""

        try:
            step1_response = await self.query(
                messages=[
                    {"role": "system", "content": "You are a company identification specialist. Return accurate, verified company data in JSON format."},
                    {"role": "user", "content": step1_prompt}
                ],
                temperature=0.1,
                return_citations=True,
                search_recency_filter="year",
                response_format=step1_schema
            )

            step1_content = step1_response["choices"][0]["message"]["content"]
            step1_citations = step1_response.get("citations", [])
            all_citations.extend(step1_citations)

            identifiers = json.loads(step1_content)
            logger.info(f"Step 1 complete: {identifiers.get('company_full_name')} in {identifiers.get('industry')}")

        except Exception as e:
            logger.error(f"Step 1 failed: {e}")
            identifiers = {
                "official_domain": company_domain,
                "company_full_name": company_name,
                "industry": "Unknown"
            }

        # STEP 2: Targeted business news (use identifiers from Step 1)
        logger.info(f"Deep Research Step 2/3: Business news for {identifiers.get('company_full_name')}")

        step2_schema = {
            "type": "json_schema",
            "json_schema": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "news_items": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "date": {"type": "string"},
                                    "headline": {"type": "string"},
                                    "description": {"type": "string"},
                                    "category": {"type": "string"},
                                    "impact": {"type": "string"}
                                },
                                "required": ["headline", "description", "category"]
                            }
                        }
                    },
                    "required": ["news_items"]
                }
            }
        }

        official_name = identifiers.get("company_full_name", company_name)
        official_domain = identifiers.get("official_domain", company_domain)
        ticker = identifiers.get("stock_ticker", "")
        brands = identifiers.get("key_brands", [])

        step2_prompt = f"""Find ALL recent business news for {official_name} (domain: {official_domain})

Company identifiers:
- Industry: {identifiers.get('industry')}
- HQ: {identifiers.get('hq_location')}
- Stock ticker: {ticker if ticker else 'N/A'}
- Brands: {', '.join(brands[:5]) if brands else 'N/A'}

SEARCH STRATEGY:
1. Company site: site:{official_domain}
2. News sources: {news_sources}
3. Stock exchange: {ticker if ticker else official_name} financial reports, earnings
4. Press releases and investor relations
5. Industry publications and trade news

TARGET (last 12 months):
- Mergers, acquisitions, divestitures (e.g., buying subsidiaries, selling brands)
- Expansion: new stores, franchises, markets, geographic growth
- Financial results: quarterly earnings, revenue, profit, guidance
- Partnerships, collaborations, licensing deals
- Leadership changes, executive appointments
- Product launches, brand initiatives, strategic pivots
- Awards, rankings, industry recognition
- Restructuring, closures, or major operational changes

CRITICAL: Include financial news (earnings, revenue growth), franchise/store expansion, acquisition activity, and partnership deals. Be exhaustive - we need a complete picture."""

        try:
            step2_response = await self.query(
                messages=[
                    {"role": "system", "content": "You are a business news analyst. Extract comprehensive news in JSON format."},
                    {"role": "user", "content": step2_prompt}
                ],
                temperature=0.2,
                return_citations=True,
                search_recency_filter="year",
                response_format=step2_schema
            )

            step2_content = step2_response["choices"][0]["message"]["content"]
            step2_citations = step2_response.get("citations", [])
            all_citations.extend(step2_citations)

            business_news = json.loads(step2_content)
            logger.info(f"Step 2 complete: {len(business_news.get('news_items', []))} business news items")

        except Exception as e:
            logger.error(f"Step 2 failed: {e}")
            business_news = {"news_items": []}

        # STEP 3: Deep dive on cyber/hiring signals
        logger.info(f"Deep Research Step 3/3: Cyber & hiring signals")

        step3_schema = {
            "type": "json_schema",
            "json_schema": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "hiring_signals": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "role": {"type": "string"},
                                    "description": {"type": "string"},
                                    "source": {"type": "string"}
                                },
                                "required": ["description"]
                            }
                        },
                        "cyber_signals": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "type": {"type": "string"},
                                    "description": {"type": "string"},
                                    "date": {"type": "string"}
                                },
                                "required": ["description"]
                            }
                        },
                        "leadership_changes": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "person": {"type": "string"},
                                    "role": {"type": "string"},
                                    "description": {"type": "string"}
                                },
                                "required": ["description"]
                            }
                        }
                    },
                    "required": ["hiring_signals", "cyber_signals", "leadership_changes"]
                }
            }
        }

        ciso_name = identifiers.get("ciso_name", "")

        step3_prompt = f"""Deep dive on cyber and hiring signals for {official_name}

Company identifiers:
- Domain: {official_domain}
- CISO/Security Leader: {ciso_name if ciso_name else 'Unknown'}
- Industry: {identifiers.get('industry')}

Search:
1. LinkedIn jobs at {official_name}: security, CISO, SOC, IT roles
2. Careers page: careers.{official_domain} or {official_domain}/careers
3. Cyber incidents: breaches, vulnerabilities, security news about {official_name}
4. Security certifications: ISO 27001, SOC2, compliance achievements
5. Leadership changes: new CISO, CTO, security appointments

Return:
- hiring_signals: Open security/IT roles, team expansion
- cyber_signals: Incidents, certifications, security achievements
- leadership_changes: New security/IT executives

Be thorough - these signals are critical for sales outreach."""

        try:
            step3_response = await self.query(
                messages=[
                    {"role": "system", "content": "You are a cybersecurity intelligence analyst. Extract hiring and security signals in JSON format."},
                    {"role": "user", "content": step3_prompt}
                ],
                temperature=0.2,
                return_citations=True,
                search_recency_filter="year",
                response_format=step3_schema
            )

            step3_content = step3_response["choices"][0]["message"]["content"]
            step3_citations = step3_response.get("citations", [])
            all_citations.extend(step3_citations)

            signals = json.loads(step3_content)
            logger.info(f"Step 3 complete: {len(signals.get('hiring_signals', []))} hiring signals, {len(signals.get('cyber_signals', []))} cyber signals")

        except Exception as e:
            logger.error(f"Step 3 failed: {e}")
            signals = {"hiring_signals": [], "cyber_signals": [], "leadership_changes": []}

        # Format final output as markdown
        formatted_output = []

        # Business News Section
        if business_news.get("news_items"):
            formatted_output.append("**Recent Business News**\n")
            for item in business_news["news_items"]:
                date_str = f"[{item['date']}] " if item.get("date") else ""
                formatted_output.append(f"• {date_str}**{item['headline']}** — {item['description']}")
                if item.get("impact"):
                    formatted_output.append(f"  Impact: {item['impact']}")
            formatted_output.append("")

        # Leadership Changes
        if signals.get("leadership_changes"):
            formatted_output.append("**Leadership Changes**\n")
            for item in signals["leadership_changes"]:
                person = f"{item['person']} - " if item.get("person") else ""
                role = f"({item['role']}) " if item.get("role") else ""
                formatted_output.append(f"• {person}{role}{item['description']}")
            formatted_output.append("")

        # Hiring Signals
        if signals.get("hiring_signals"):
            formatted_output.append("**Hiring Activity**\n")
            for item in signals["hiring_signals"]:
                role = f"{item['role']}: " if item.get("role") else ""
                formatted_output.append(f"• {role}{item['description']}")
            formatted_output.append("")

        # Cyber Signals
        if signals.get("cyber_signals"):
            formatted_output.append("**Security & Compliance**\n")
            for item in signals["cyber_signals"]:
                type_str = f"[{item['type']}] " if item.get("type") else ""
                date_str = f"({item['date']}) " if item.get("date") else ""
                formatted_output.append(f"• {type_str}{date_str}{item['description']}")
            formatted_output.append("")

        final_content = "\n".join(formatted_output).strip() if formatted_output else "No significant recent updates found."

        logger.info(f"Deep research complete for {company_name}: {len(all_citations)} total sources")

        return {
            "content": final_content,
            "citations": list(set(all_citations))  # Deduplicate citations
        }


# Global instance
_perplexity_client: Optional[PerplexityClient] = None


def get_perplexity_client() -> PerplexityClient:
    """Get or create global Perplexity client instance"""
    global _perplexity_client
    if _perplexity_client is None:
        _perplexity_client = PerplexityClient()
    return _perplexity_client

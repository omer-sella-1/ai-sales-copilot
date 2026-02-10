"""
Discover Salesforce Opportunity fields.

Run this to see all available fields in your Salesforce org.
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.salesforce import salesforce_service


async def discover_fields():
    """Discover all Opportunity fields"""

    print("=" * 80)
    print("SALESFORCE OPPORTUNITY FIELD DISCOVERY")
    print("=" * 80)
    print()

    # Get Opportunity metadata
    print("Fetching Opportunity object metadata...")
    response = await salesforce_service._request_metadata()

    fields = response.get("fields", [])

    print(f"\n✓ Found {len(fields)} total fields\n")

    # Separate into categories
    standard_fields = [f for f in fields if not f.get("custom", False)]
    custom_fields = [f for f in fields if f.get("custom", False)]
    meddicc_fields = [
        f for f in fields
        if "meddic" in f.get("name", "").lower() or
           "metric" in f.get("name", "").lower() or
           "champion" in f.get("name", "").lower() or
           "decision" in f.get("name", "").lower() or
           "pain" in f.get("name", "").lower() or
           "competition" in f.get("name", "").lower()
    ]

    # Print standard fields
    print("=" * 80)
    print(f"STANDARD FIELDS ({len(standard_fields)})")
    print("=" * 80)
    for f in standard_fields:
        print(f"  {f.get('name'):40} {f.get('type'):15} {f.get('label')}")

    # Print custom fields
    print("\n" + "=" * 80)
    print(f"CUSTOM FIELDS ({len(custom_fields)})")
    print("=" * 80)
    for f in custom_fields:
        print(f"  {f.get('name'):40} {f.get('type'):15} {f.get('label')}")

    # Print MEDDICC-related fields
    print("\n" + "=" * 80)
    print(f"MEDDICC-RELATED FIELDS ({len(meddicc_fields)})")
    print("=" * 80)
    for f in meddicc_fields:
        print(f"  {f.get('name'):40} {f.get('type'):15} {f.get('label')}")

    # Get a sample opportunity
    print("\n" + "=" * 80)
    print("SAMPLE OPPORTUNITY (with populated fields)")
    print("=" * 80)

    soql = """
        SELECT FIELDS(ALL)
        FROM Opportunity
        WHERE IsClosed = false
        ORDER BY LastModifiedDate DESC
        LIMIT 1
    """

    try:
        result = await salesforce_service._query(soql)
        if result.get("totalSize", 0) > 0:
            opp = result["records"][0]
            print(f"\nOpportunity: {opp.get('Name')}")
            print(f"Account: {opp.get('Account', {}).get('Name') if opp.get('Account') else 'N/A'}")
            print(f"Stage: {opp.get('StageName')}")
            print(f"Amount: ${opp.get('Amount', 0):,.2f}")
            print(f"\nAll populated fields:")
            for key, value in sorted(opp.items()):
                if value is not None and key != "attributes":
                    # Truncate long values
                    val_str = str(value)
                    if len(val_str) > 60:
                        val_str = val_str[:57] + "..."
                    print(f"  {key:40} = {val_str}")
        else:
            print("No open opportunities found")
    except Exception as e:
        print(f"⚠️  Could not fetch sample opportunity: {e}")
        print("   (FIELDS(ALL) may not be supported, trying specific fields...)")

        # Fallback: query with specific fields
        soql_fallback = """
            SELECT Id, Name, AccountId, Account.Name, StageName, Amount,
                   CloseDate, OwnerId, Owner.Name, CreatedDate
            FROM Opportunity
            WHERE IsClosed = false
            ORDER BY LastModifiedDate DESC
            LIMIT 1
        """
        result = await salesforce_service._query(soql_fallback)
        if result.get("totalSize", 0) > 0:
            opp = result["records"][0]
            print(f"\nOpportunity: {opp.get('Name')}")
            print(f"Account: {opp.get('Account', {}).get('Name')}")
            print(f"Stage: {opp.get('StageName')}")
            print(f"Amount: ${opp.get('Amount', 0):,.2f}")


async def _request_metadata():
    """Helper to get object metadata"""
    import httpx

    if not salesforce_service.access_token or not salesforce_service.instance_url:
        raise Exception("Not authenticated")

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{salesforce_service.instance_url}/services/data/v60.0/sobjects/Opportunity/describe",
            headers={"Authorization": f"Bearer {salesforce_service.access_token}"}
        )

        if response.status_code == 401:
            await salesforce_service._refresh_access_token()
            response = await client.get(
                f"{salesforce_service.instance_url}/services/data/v60.0/sobjects/Opportunity/describe",
                headers={"Authorization": f"Bearer {salesforce_service.access_token}"}
            )

        if response.status_code != 200:
            raise Exception(f"Failed to describe Opportunity: {response.json()}")

        return response.json()


# Monkey-patch the method
salesforce_service._request_metadata = _request_metadata


if __name__ == "__main__":
    asyncio.run(discover_fields())

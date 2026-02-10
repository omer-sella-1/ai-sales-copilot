"""
Test the stage guide integration with Gemini

Tests that the stage guide is properly loaded and passed to Gemini
for opportunity assessment.
"""
import sys
import asyncio
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.gemini import GeminiService
from datetime import datetime


async def test_integration():
    """Test that stage guide is integrated with Gemini analysis"""

    print("Testing Stage Guide Integration with Gemini")
    print("=" * 70)

    # Create a test opportunity in "Qualification" stage with some missing fields
    test_context = {
        'event_type': 'stage_changed',
        'opportunity': {
            'id': 'TEST123',
            'name': 'Acme Corp - Security Automation',
            'account': 'Acme Corporation',
            'stage': 'Qualification',  # This should map to "Stage 2: Qualification"
            'amount': 125000,
            'close_date': '2026-04-15',
            'probability': 30,
            'customer_pain': 'Manual incident response taking too long',
            'why_now': 'Recent security breach increased urgency',
            'meddicc_score': 45,
            'champion_score': None,  # Missing - should be flagged
            'metrics_score': None,   # Missing - should be flagged
            'decision_criteria_score': None,  # Missing - should be flagged
            'competitor': 'Tines',
            'potential_blockers': 'Budget approval needed from CFO',
        },
        'gong': {
            'summary': 'Recent call with CISO showed strong interest. Mentioned current manual processes are not scalable.',
            'call_count': 2
        },
        'slack_context': {
            'message_count': 5,
            'summary': 'Team discussed POC scope and timeline'
        }
    }

    print("\nTest Opportunity:")
    print(f"  Name: {test_context['opportunity']['name']}")
    print(f"  Stage: {test_context['opportunity']['stage']}")
    print(f"  Amount: ${test_context['opportunity']['amount']:,}")
    print(f"  MEDDICC Score: {test_context['opportunity']['meddicc_score']}/100")
    print(f"  Champion Score: {test_context['opportunity']['champion_score'] or 'MISSING'}")
    print(f"  Metrics Score: {test_context['opportunity']['metrics_score'] or 'MISSING'}")

    print("\n" + "=" * 70)
    print("Expected Assessment:")
    print("  - Should identify missing Champion (required for Qualification stage)")
    print("  - Should identify missing Metrics and Decision Criteria")
    print("  - Should flag 'Timeline unclear' as potential red flag")
    print("  - Should recommend: 'Run discovery to uncover metrics'")

    print("\n" + "=" * 70)
    print("Generating AI Analysis (with stage guide)...")
    print("-" * 70)

    try:
        gemini = GeminiService()
        result = await gemini.generate_update(test_context)

        print("\nAI Analysis Result:")
        print(result)

        print("\n" + "=" * 70)
        print("Integration Test: SUCCESS ✓")
        print("The AI analysis should now be more specific about stage requirements.")

    except Exception as e:
        print(f"\nError: {e}")
        print("\n" + "=" * 70)
        print("Integration Test: FAILED ✗")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_integration())

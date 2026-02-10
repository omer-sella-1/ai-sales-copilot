"""
Quick test for sales stage extractor
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.sales_stage_extractor import sales_stage_extractor


def test_extractor():
    print("Testing Sales Stage Extractor")
    print("=" * 60)

    # Test 1: Get all mappings
    print("\n1. All stage mappings:")
    mappings = sales_stage_extractor.get_all_mappings()
    for sf_stage, guide_section in sorted(mappings.items()):
        print(f"   {sf_stage:30} → {guide_section}")

    # Test 2: Extract a specific stage
    test_stages = ["Qualification", "Discovery", "POC", "Closed Won"]

    for stage in test_stages:
        print(f"\n2. Extracting guide for '{stage}':")
        print("-" * 60)
        guide = sales_stage_extractor.get_stage_guide(stage)
        if guide:
            # Print first 500 chars
            print(guide[:500] + "..." if len(guide) > 500 else guide)
        else:
            print(f"   No guide found for '{stage}'")

    # Test 3: Test unmapped stage
    print(f"\n3. Testing unmapped stage 'Invalid Stage':")
    print("-" * 60)
    guide = sales_stage_extractor.get_stage_guide("Invalid Stage")
    print(f"   Result: {guide}")


if __name__ == "__main__":
    test_extractor()

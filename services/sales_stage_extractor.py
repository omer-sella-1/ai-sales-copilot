"""
Sales Stage Guide Extractor

Parses the sales guide markdown and extracts the relevant stage section
based on Salesforce stage name.
"""
import re
import logging
from pathlib import Path
from typing import Optional, Dict

logger = logging.getLogger(__name__)

# Path to sales guide
SALES_GUIDE_PATH = Path(__file__).parent.parent / "docs" / "professional_reference" / "sales_guide.md"


class SalesStageExtractor:
    """
    Extracts stage-specific guidance from the sales guide based on Salesforce stage
    """

    def __init__(self, guide_path: Path = SALES_GUIDE_PATH):
        self.guide_path = guide_path
        self._guide_content: Optional[str] = None
        self._stage_mapping: Optional[Dict[str, str]] = None

    def _load_guide(self) -> str:
        """Load the sales guide content"""
        if self._guide_content is None:
            try:
                with open(self.guide_path, 'r', encoding='utf-8') as f:
                    self._guide_content = f.read()
                logger.info(f"Loaded sales guide from {self.guide_path}")
            except Exception as e:
                logger.error(f"Failed to load sales guide: {e}")
                raise
        return self._guide_content

    def _parse_mapping(self) -> Dict[str, str]:
        """
        Parse the Salesforce stage mapping section.

        Returns a dict mapping Salesforce stage names (lowercase) to guide section titles.
        Example: {"prospecting": "Stage 1: Pre-Qualification", "lead": "Stage 1: Pre-Qualification"}
        """
        if self._stage_mapping is not None:
            return self._stage_mapping

        content = self._load_guide()
        self._stage_mapping = {}

        # Find the mapping section (between "## Salesforce Stage Mapping" and "---")
        mapping_pattern = r'## Salesforce Stage Mapping\s*\n.*?\n(.*?)\n---'
        match = re.search(mapping_pattern, content, re.DOTALL)

        if not match:
            logger.warning("No Salesforce Stage Mapping section found in guide")
            return self._stage_mapping

        mapping_section = match.group(1)

        # Parse each mapping line: "- **Stage1, Stage2** → Stage X: Name"
        line_pattern = r'-\s*\*\*(.*?)\*\*\s*→\s*(Stage \d+:.*?)(?:\n|$)'
        for match in re.finditer(line_pattern, mapping_section):
            sf_stages = match.group(1)  # e.g., "Prospecting, Lead"
            guide_section = match.group(2).strip()  # e.g., "Stage 1: Pre-Qualification"

            # Split multiple Salesforce stages and map each to the guide section
            for stage in sf_stages.split(','):
                stage_clean = stage.strip().lower()
                self._stage_mapping[stage_clean] = guide_section
                logger.debug(f"Mapped '{stage_clean}' → '{guide_section}'")

        logger.info(f"Loaded {len(self._stage_mapping)} stage mappings")
        return self._stage_mapping

    def _extract_stage_section(self, guide_section_title: str) -> Optional[str]:
        """
        Extract the full stage section from the guide.

        Args:
            guide_section_title: e.g., "Stage 1: Pre-Qualification"

        Returns:
            Full text of the stage section including all subsections
        """
        content = self._load_guide()

        # Escape special regex characters in the title
        escaped_title = re.escape(guide_section_title)

        # Pattern to match from "## Stage X: Title" to the next "---" or "## Stage" or end of content
        pattern = rf'## {escaped_title}\s*\n(.*?)(?=\n---\n## Stage|\n## Cross-Stage|\Z)'
        match = re.search(pattern, content, re.DOTALL)

        if match:
            stage_content = match.group(1).strip()
            logger.debug(f"Extracted {len(stage_content)} chars for '{guide_section_title}'")
            return f"## {guide_section_title}\n\n{stage_content}"

        logger.warning(f"Could not extract section for '{guide_section_title}'")
        return None

    def get_stage_guide(self, salesforce_stage: str) -> Optional[str]:
        """
        Get the full stage guide section for a given Salesforce stage name.

        Args:
            salesforce_stage: The StageName from Salesforce (e.g., "Qualification", "Discovery")

        Returns:
            Full markdown text of the guide section, or None if no mapping found
        """
        if not salesforce_stage:
            logger.warning("No stage name provided")
            return None

        # Normalize stage name
        stage_normalized = salesforce_stage.strip().lower()

        # Get mapping
        mapping = self._parse_mapping()

        # Find the guide section
        guide_section_title = mapping.get(stage_normalized)

        if not guide_section_title:
            logger.warning(f"No mapping found for Salesforce stage '{salesforce_stage}'")
            return None

        # Extract the section
        return self._extract_stage_section(guide_section_title)

    def get_all_mappings(self) -> Dict[str, str]:
        """
        Get all stage mappings (for debugging/validation).

        Returns:
            Dict of salesforce_stage (lowercase) → guide_section_title
        """
        return self._parse_mapping()


# Singleton instance
sales_stage_extractor = SalesStageExtractor()

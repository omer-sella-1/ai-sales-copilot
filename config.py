"""
Configuration for Closer Bot

Loads credentials from environment variables.
"""

import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()


class Config:
    """Configuration class"""

    # Salesforce
    SALESFORCE_CONSUMER_KEY = os.getenv("SALESFORCE_CONSUMER_KEY")
    SALESFORCE_CONSUMER_SECRET = os.getenv("SALESFORCE_CONSUMER_SECRET")
    SALESFORCE_SANDBOX = os.getenv("SALESFORCE_SANDBOX", "false").lower() == "true"
    SALESFORCE_INSTANCE_URL = os.getenv(
        "SALESFORCE_INSTANCE_URL",
        "https://torq--revsandbox.sandbox.lightning.force.com"
    )

    # Gong
    GONG_BASE_URL = os.getenv("GONG_BASE_URL", "https://us-66463.api.gong.io")
    GONG_ACCESS_KEY = os.getenv("GONG_ACCESS_KEY")
    GONG_ACCESS_KEY_SECRET = os.getenv("GONG_ACCESS_KEY_SECRET")

    # Gemini
    GOOGLE_GEMINI_API_KEY = os.getenv("GOOGLE_GEMINI_API_KEY")

    # Slack (for Phase 1)
    SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
    SLACK_APP_TOKEN = os.getenv("SLACK_APP_TOKEN")


# Singleton instance
config = Config()

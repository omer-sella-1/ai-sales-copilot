"""
Database configuration and models using SQLAlchemy with SQLite
"""
import os
from datetime import datetime
from sqlalchemy import create_engine, Column, String, DateTime, Text, JSON, Boolean, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Database configuration
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "copilot.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # Needed for SQLite
    echo=False  # Set to True for SQL debugging
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Database Models

class OpportunityChannelMapping(Base):
    """Maps Salesforce Opportunity IDs to Slack Channel IDs"""
    __tablename__ = "opportunity_channel_mappings"

    opportunity_id = Column(String, primary_key=True, index=True)
    opportunity_name = Column(String, nullable=False)
    slack_channel_id = Column(String, nullable=False, index=True)
    slack_channel_name = Column(String, nullable=False)
    account_id = Column(String, index=True)
    account_name = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class WebhookEvent(Base):
    """Stores all incoming webhook events for audit and debugging"""
    __tablename__ = "webhook_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_type = Column(String, nullable=False, index=True)  # 'opportunity_created', 'stage_changed'
    opportunity_id = Column(String, nullable=False, index=True)
    payload = Column(JSON, nullable=False)  # Full webhook payload
    received_at = Column(DateTime, default=datetime.utcnow, index=True)
    processed = Column(Boolean, default=False, index=True)
    processed_at = Column(DateTime, nullable=True)
    error = Column(Text, nullable=True)


class ProcessingLog(Base):
    """Detailed logs of each processing step for debugging"""
    __tablename__ = "processing_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    webhook_event_id = Column(Integer, nullable=False, index=True)
    opportunity_id = Column(String, nullable=False, index=True)
    step = Column(String, nullable=False)  # 'parse', 'fetch_salesforce', 'fetch_gong', 'build_message', 'send_slack'
    status = Column(String, nullable=False)  # 'started', 'success', 'failed', 'skipped'
    details = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)


class SlackMessage(Base):
    """Stores sent Slack messages for reference"""
    __tablename__ = "slack_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    opportunity_id = Column(String, nullable=False, index=True)
    slack_channel_id = Column(String, nullable=False, index=True)
    slack_message_ts = Column(String, nullable=False)  # Slack message timestamp (unique ID)
    message_type = Column(String, nullable=False)  # 'new_opportunity', 'stage_change', 'update'
    message_content = Column(JSON, nullable=False)  # Full Slack message blocks
    sent_at = Column(DateTime, default=datetime.utcnow, index=True)


def init_db():
    """Initialize database and create all tables"""
    Base.metadata.create_all(bind=engine)


def close_db():
    """Close database connections"""
    engine.dispose()


def get_db():
    """Dependency for getting database sessions"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

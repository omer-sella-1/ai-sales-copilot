"""
Progress Manager for Research Sessions

Stores progress updates in memory for polling-based progress tracking.
This replaces WebSocket for better compatibility with Lightsail architecture.
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class ProgressUpdate:
    """A single progress update"""
    type: str  # 'progress', 'warning', 'error', 'complete'
    message: str
    progress: int = 0
    stage: Optional[str] = None
    timestamp: Optional[str] = None
    data: Optional[Dict] = None
    sequences_count: Optional[int] = None


@dataclass
class StepProgress:
    """Progress tracking for a single workflow step"""
    step_key: str  # "validate_urls", "enrich_personas", etc.
    step_label: str  # "Validating URLs", "Enriching Personas", etc.
    status: str  # "pending", "in_progress", "completed"
    current_item: Optional[str] = None  # "Currently enriching: Sarah Chen at Acme Corp"
    completed_count: Optional[int] = None  # 3
    total_count: Optional[int] = None  # 5
    result_summary: Optional[str] = None  # "3 valid URLs", "5/5 personas enriched"
    progress_percentage: Optional[int] = None  # For overall progress bar


class ProgressManager:
    """Manages progress updates for research sessions"""

    def __init__(self):
        # session_id -> List of ProgressUpdate (legacy messages)
        self.progress_updates: Dict[str, List[ProgressUpdate]] = {}
        # session_id -> List of StepProgress (new step-based tracking)
        self.step_progress: Dict[str, List[StepProgress]] = {}
        # session_id -> domain -> List of StepProgress (domain-level step tracking)
        self.domain_step_progress: Dict[str, Dict[str, List[StepProgress]]] = {}
        # Track total domains per session for aggregation
        self.session_domain_count: Dict[str, int] = {}
        # Track when session last updated (for cleanup)
        self.last_update_time: Dict[str, datetime] = {}

    def add_update(self, session_id: str, update: ProgressUpdate):
        """Add a progress update for a session"""
        if session_id not in self.progress_updates:
            self.progress_updates[session_id] = []

        # Add timestamp
        if not update.timestamp:
            update.timestamp = datetime.utcnow().isoformat()

        self.progress_updates[session_id].append(update)
        self.last_update_time[session_id] = datetime.utcnow()

        logger.debug(f"Added {update.type} update for session {session_id}: {update.message}")

    def get_updates(self, session_id: str, since_index: int = 0) -> Dict:
        """
        Get progress updates for a session

        Args:
            session_id: Research session ID
            since_index: Return updates after this index (for incremental polling)

        Returns:
            Dict with updates and current index
        """
        if session_id not in self.progress_updates:
            return {
                "updates": [],
                "current_index": 0,
                "has_more": False
            }

        updates = self.progress_updates[session_id][since_index:]

        return {
            "updates": [asdict(u) for u in updates],
            "current_index": len(self.progress_updates[session_id]),
            "has_more": False  # Not used currently, but could be useful for pagination
        }

    def clear_session(self, session_id: str):
        """Clear progress updates for a session"""
        if session_id in self.progress_updates:
            del self.progress_updates[session_id]
        if session_id in self.step_progress:
            del self.step_progress[session_id]
        if session_id in self.last_update_time:
            del self.last_update_time[session_id]
        logger.info(f"Cleared progress for session {session_id}")

    def cleanup_old_sessions(self, hours: int = 24):
        """
        Clean up progress updates for sessions older than specified hours

        Args:
            hours: Remove sessions not updated in this many hours
        """
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        sessions_to_remove = []

        for session_id, last_update in self.last_update_time.items():
            if last_update < cutoff:
                sessions_to_remove.append(session_id)

        for session_id in sessions_to_remove:
            self.clear_session(session_id)

        if sessions_to_remove:
            logger.info(f"Cleaned up {len(sessions_to_remove)} old sessions")

    def send_progress(self, session_id: str, message: str, progress: int, stage: str = None):
        """Send a progress update"""
        self.add_update(session_id, ProgressUpdate(
            type="progress",
            message=message,
            progress=progress,
            stage=stage
        ))

    def send_warning(self, session_id: str, message: str, data: Dict = None):
        """Send a warning message"""
        self.add_update(session_id, ProgressUpdate(
            type="warning",
            message=message,
            data=data or {}
        ))

    def send_error(self, session_id: str, message: str, data: Dict = None):
        """Send an error message"""
        self.add_update(session_id, ProgressUpdate(
            type="error",
            message=message,
            data=data or {}
        ))

    def send_complete(self, session_id: str, sequences_count: int):
        """Send completion message"""
        self.add_update(session_id, ProgressUpdate(
            type="complete",
            message="💀 Research complete!",
            progress=100,
            sequences_count=sequences_count
        ))

    # === New Step-Based Progress Methods ===

    def initialize_steps(self, session_id: str):
        """Initialize workflow steps for a session (BDR 6-node workflow)"""
        steps = [
            StepProgress(
                step_key="salesforce_deepdive",
                step_label="Salesforce Deep Dive",
                status="pending",
                progress_percentage=0
            ),
            StepProgress(
                step_key="internal_communications",
                step_label="Internal Communications",
                status="pending",
                progress_percentage=15
            ),
            StepProgress(
                step_key="external_signals",
                step_label="External Signals",
                status="pending",
                progress_percentage=30
            ),
            StepProgress(
                step_key="job_posting_intelligence",
                step_label="Job Intelligence",
                status="pending",
                progress_percentage=50
            ),
            StepProgress(
                step_key="persona_mapping",
                step_label="Persona Mapping",
                status="pending",
                progress_percentage=70
            ),
            StepProgress(
                step_key="synthesize_story",
                step_label="AI Synthesis",
                status="pending",
                progress_percentage=90
            )
        ]
        self.step_progress[session_id] = steps
        self.last_update_time[session_id] = datetime.utcnow()
        logger.debug(f"Initialized {len(steps)} steps for session {session_id}")

    def update_step(
        self,
        session_id: str,
        step_key: str,
        status: Optional[str] = None,
        current_item: Optional[str] = None,
        completed_count: Optional[int] = None,
        total_count: Optional[int] = None,
        result_summary: Optional[str] = None
    ):
        """
        Update a specific step's progress

        Args:
            session_id: Research session ID
            step_key: Step identifier (e.g., "enrich_personas")
            status: New status (pending/in_progress/completed)
            current_item: Current item being processed (e.g., "Enriching Sarah Chen at Acme Corp")
            completed_count: Number of items completed
            total_count: Total items to process
            result_summary: Summary when step completes (e.g., "3 personas enriched")
        """
        if session_id not in self.step_progress:
            self.initialize_steps(session_id)

        # Find the step and update it
        for step in self.step_progress[session_id]:
            if step.step_key == step_key:
                if status is not None:
                    step.status = status
                if current_item is not None:
                    step.current_item = current_item
                if completed_count is not None:
                    step.completed_count = completed_count
                if total_count is not None:
                    step.total_count = total_count
                if result_summary is not None:
                    step.result_summary = result_summary

                self.last_update_time[session_id] = datetime.utcnow()
                logger.debug(f"Updated step {step_key} for session {session_id}: status={status}, current={current_item}")
                break

    def start_step(self, session_id: str, step_key: str, total_count: Optional[int] = None):
        """Mark a step as in_progress"""
        self.update_step(
            session_id=session_id,
            step_key=step_key,
            status="in_progress",
            completed_count=0,
            total_count=total_count
        )

    def complete_step(self, session_id: str, step_key: str, result_summary: str):
        """Mark a step as completed with a summary"""
        self.update_step(
            session_id=session_id,
            step_key=step_key,
            status="completed",
            current_item=None,
            result_summary=result_summary
        )

    def update_step_item(
        self,
        session_id: str,
        step_key: str,
        current_item: str,
        completed_count: int,
        total_count: int
    ):
        """
        Update the current item being processed in a step

        Example: update_step_item(session_id, "enrich_personas", "Enriching Sarah Chen at Acme Corp", 2, 5)
        """
        self.update_step(
            session_id=session_id,
            step_key=step_key,
            current_item=current_item,
            completed_count=completed_count,
            total_count=total_count
        )

    # === Domain-Aware Step Tracking (for parallel domain research) ===

    def set_session_domains(self, session_id: str, total_domains: int):
        """
        Set the total number of domains for a session
        Must be called before domain-level step tracking
        """
        self.session_domain_count[session_id] = total_domains
        logger.debug(f"Session {session_id} will process {total_domains} domains")

    def initialize_domain_steps(self, session_id: str, domain: str):
        """Initialize workflow steps for a specific domain"""
        if session_id not in self.domain_step_progress:
            self.domain_step_progress[session_id] = {}

        steps = [
            StepProgress(
                step_key="salesforce_deepdive",
                step_label="Salesforce Deep Dive",
                status="pending",
                progress_percentage=0
            ),
            StepProgress(
                step_key="internal_communications",
                step_label="Internal Communications",
                status="pending",
                progress_percentage=15
            ),
            StepProgress(
                step_key="external_signals",
                step_label="External Signals",
                status="pending",
                progress_percentage=30
            ),
            StepProgress(
                step_key="job_posting_intelligence",
                step_label="Job Intelligence",
                status="pending",
                progress_percentage=50
            ),
            StepProgress(
                step_key="persona_mapping",
                step_label="Persona Mapping",
                status="pending",
                progress_percentage=70
            ),
            StepProgress(
                step_key="synthesize_story",
                step_label="AI Synthesis",
                status="pending",
                progress_percentage=90
            )
        ]
        self.domain_step_progress[session_id][domain] = steps
        self.last_update_time[session_id] = datetime.utcnow()
        logger.debug(f"Initialized {len(steps)} steps for domain {domain} in session {session_id}")

    def update_step_for_domain(
        self,
        session_id: str,
        domain: str,
        step_key: str,
        status: Optional[str] = None,
        current_item: Optional[str] = None,
        completed_count: Optional[int] = None,
        total_count: Optional[int] = None,
        result_summary: Optional[str] = None
    ):
        """
        Update a specific step's progress for a specific domain

        Args:
            session_id: Research session ID
            domain: Domain being processed (e.g., "acme.com")
            step_key: Step identifier (e.g., "synthesize_story")
            status: New status (pending/in_progress/completed)
            current_item: Current item being processed
            completed_count: Number of items completed
            total_count: Total items to process
            result_summary: Summary when step completes
        """
        if session_id not in self.domain_step_progress:
            self.domain_step_progress[session_id] = {}

        if domain not in self.domain_step_progress[session_id]:
            self.initialize_domain_steps(session_id, domain)

        # Find the step and update it
        for step in self.domain_step_progress[session_id][domain]:
            if step.step_key == step_key:
                if status is not None:
                    step.status = status
                if current_item is not None:
                    step.current_item = current_item
                if completed_count is not None:
                    step.completed_count = completed_count
                if total_count is not None:
                    step.total_count = total_count
                if result_summary is not None:
                    step.result_summary = result_summary

                self.last_update_time[session_id] = datetime.utcnow()
                logger.debug(f"Updated step {step_key} for domain {domain} in session {session_id}: status={status}")
                break

    def start_step_for_domain(self, session_id: str, domain: str, step_key: str, total_count: Optional[int] = None):
        """Mark a step as in_progress for a specific domain"""
        self.update_step_for_domain(
            session_id=session_id,
            domain=domain,
            step_key=step_key,
            status="in_progress",
            completed_count=0,
            total_count=total_count
        )

    def complete_step_for_domain(self, session_id: str, domain: str, step_key: str, result_summary: str):
        """Mark a step as completed for a specific domain"""
        self.update_step_for_domain(
            session_id=session_id,
            domain=domain,
            step_key=step_key,
            status="completed",
            current_item=None,
            result_summary=result_summary
        )

    def _aggregate_domain_steps(self, session_id: str) -> List[StepProgress]:
        """
        Aggregate domain-level steps to session-level steps

        Rules:
        - Status is "pending" if ALL domains are pending
        - Status is "in_progress" if ANY domain is in_progress or has mixed statuses
        - Status is "completed" ONLY if ALL domains are completed
        - Shows "X/Y domains" in current_item during in_progress
        """
        if session_id not in self.domain_step_progress:
            return []

        domains = self.domain_step_progress[session_id]
        if not domains:
            return []

        # Get all unique step keys from first domain
        first_domain_steps = list(domains.values())[0]
        step_keys = [step.step_key for step in first_domain_steps]

        aggregated_steps = []
        total_domains = self.session_domain_count.get(session_id, len(domains))

        for idx, step_key in enumerate(step_keys):
            # Gather status from all domains for this step
            domain_statuses = []
            domain_summaries = []
            step_label = None
            progress_percentage = None

            for domain, steps in domains.items():
                for step in steps:
                    if step.step_key == step_key:
                        domain_statuses.append(step.status)
                        if step.result_summary:
                            domain_summaries.append(f"{domain}: {step.result_summary}")
                        if step_label is None:
                            step_label = step.step_label
                            progress_percentage = step.progress_percentage
                        break

            # Aggregate status
            completed_domains = domain_statuses.count("completed")
            in_progress_domains = domain_statuses.count("in_progress")
            pending_domains = domain_statuses.count("pending")

            if completed_domains == total_domains:
                # All domains completed
                aggregated_status = "completed"
                current_item = None
                result_summary = f"{completed_domains}/{total_domains} domains complete"
            elif in_progress_domains > 0 or completed_domains > 0:
                # At least one domain is working on it
                aggregated_status = "in_progress"
                current_item = f"Processing {completed_domains + in_progress_domains}/{total_domains} domains"
                result_summary = None
            else:
                # All pending
                aggregated_status = "pending"
                current_item = None
                result_summary = None

            aggregated_steps.append(StepProgress(
                step_key=step_key,
                step_label=step_label or step_key,
                status=aggregated_status,
                current_item=current_item,
                completed_count=completed_domains,
                total_count=total_domains,
                result_summary=result_summary,
                progress_percentage=progress_percentage
            ))

        return aggregated_steps

    def get_step_progress(self, session_id: str) -> List[Dict]:
        """
        Get current step progress for a session

        If domain-level tracking is enabled, aggregates domain steps to session level.
        Otherwise falls back to legacy session-level tracking.
        """
        # Use domain-level tracking if available
        if session_id in self.domain_step_progress and self.domain_step_progress[session_id]:
            aggregated_steps = self._aggregate_domain_steps(session_id)
            return [asdict(step) for step in aggregated_steps]

        # Fallback to legacy session-level tracking
        if session_id not in self.step_progress:
            return []

        return [asdict(step) for step in self.step_progress[session_id]]


# Global progress manager instance
progress_manager = ProgressManager()

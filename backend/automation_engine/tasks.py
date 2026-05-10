"""
Celery tasks for the automation engine.

These tasks are auto-discovered by the Celery app and run
asynchronously by Celery workers.
"""
import logging
from celery import shared_task
from django.contrib.auth import get_user_model

from .workflow_engine import WorkflowEngine

logger = logging.getLogger(__name__)

User = get_user_model()


@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,  # 1 minute between retries
    autoretry_for=(Exception,),
    name="automation_engine.run_onboarding_workflow",
)
def run_onboarding_workflow(self, user_id: int, transaction_id: str):
    """
    Celery task that runs the user onboarding workflow.

    Triggered automatically when a new user registers (via signal).
    Retries up to 3 times on failure with a 60s delay.
    """
    logger.info(
        "Starting onboarding workflow for user_id=%s (tx=%s)",
        user_id,
        transaction_id,
    )
    try:
        result = WorkflowEngine.run_onboarding(
            user_id=user_id,
            transaction_id=transaction_id,
        )
        if result.get("success"):
            logger.info(
                "Onboarding workflow completed successfully for user_id=%s",
                user_id,
            )
        else:
            logger.warning(
                "Onboarding workflow completed with issues for user_id=%s: %s",
                user_id,
                result.get("error", "unknown"),
            )
        return result
    except Exception as exc:
        logger.exception(
            "Onboarding workflow failed for user_id=%s: %s",
            user_id,
            exc,
        )
        raise self.retry(exc=exc)


@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    autoretry_for=(Exception,),
    name="automation_engine.run_notification_workflow",
)
def run_notification_workflow(self, user_id: int, transaction_id: str, payload: dict):
    """
    Celery task that runs a notification workflow.

    Can be triggered manually via the API.
    """
    logger.info(
        "Starting notification workflow for user_id=%s (tx=%s)",
        user_id,
        transaction_id,
    )
    try:
        result = WorkflowEngine.run_notification_workflow(
            user_id=user_id,
            transaction_id=transaction_id,
            payload=payload,
        )
        return result
    except Exception as exc:
        logger.exception(
            "Notification workflow failed for user_id=%s: %s",
            user_id,
            exc,
        )
        raise self.retry(exc=exc)


@shared_task(
    bind=True,
    max_retries=2,
    default_retry_delay=120,
    name="automation_engine.cleanup_stale_events",
)
def cleanup_stale_events(self):
    """
    Periodic task (e.g., run via Celery Beat) that marks workflow events
    stuck in 'running' state for more than 1 hour as failed.
    """
    from django.utils import timezone
    from datetime import timedelta
    from workflows.models import WorkflowEvent

    cutoff = timezone.now() - timedelta(hours=1)
    stale_events = WorkflowEvent.objects.filter(
        status=WorkflowEvent.Status.RUNNING,
        started_at__lt=cutoff,
    )

    count = 0
    for event in stale_events:
        event.status = WorkflowEvent.Status.FAILED
        event.error_message = "Workflow timed out (stale for >1 hour)"
        event.completed_at = timezone.now()
        event.save(update_fields=["status", "error_message", "completed_at"])
        count += 1

    logger.info("Cleaned up %d stale workflow events", count)
    return {"cleaned_up": count}

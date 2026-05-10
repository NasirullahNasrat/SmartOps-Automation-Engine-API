"""
Signals for the accounts app.

Triggers the onboarding workflow when a new user is created.
"""
import logging
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings

logger = logging.getLogger(__name__)


@receiver(post_save, sender=settings.AUTH_USER_MODEL, dispatch_uid="trigger_onboarding")
def trigger_onboarding_workflow(sender, instance, created, **kwargs):
    """
    When a new User is created, dispatch a Celery task to run
    the onboarding workflow (welcome email, SMS, admin notification, etc.).

    We import the task here to avoid circular imports at module level.
    """
    if created:
        try:
            from automation_engine.tasks import run_onboarding_workflow
            transaction_id = str(instance.user_id)
            run_onboarding_workflow.delay(
                user_id=instance.id,
                transaction_id=transaction_id,
            )
            logger.info(
                "Onboarding workflow dispatched for user %s (tx=%s)",
                instance.username,
                transaction_id,
            )
        except Exception as exc:
            logger.error(
                "Failed to dispatch onboarding workflow for user %s: %s",
                instance.username,
                exc,
            )

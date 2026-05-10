"""
Workflow Engine — the core automation logic for SmartOps.

Orchestrates multi-step workflows by executing a sequence of actions,
logging each step, and handling errors with retries.

Workflow types:
    - user_onboarding: Save data → Welcome email → SMS → Notify admin
    - notification: Send email/SMS notification
    - reporting: Generate and send reports
"""
import logging
import time
from datetime import datetime
from django.utils import timezone
from django.contrib.auth import get_user_model

from workflows.models import WorkflowEvent, AutomationLog
from .services import EmailService, SMSService, AdminNotifier

logger = logging.getLogger(__name__)

User = get_user_model()


class WorkflowEngine:
    """
    Orchestrates workflow execution.

    Each workflow is a list of steps. Each step is a callable that
    receives the workflow context and returns a dict with:
        - success: bool
        - message: str
        - duration_ms: int
        - details: dict (optional)
    """

    # Maximum retries per step
    MAX_RETRIES = 3
    # Delay between retries (seconds) — exponential backoff
    RETRY_BACKOFF = 2

    @classmethod
    def run_onboarding(cls, user_id: int, transaction_id: str) -> dict:
        """
        Execute the user onboarding workflow.

        Steps:
            1. Save user data (already done at registration)
            2. Send welcome email
            3. Send SMS notification
            4. Notify admin
            5. Mark user as onboarded

        Returns:
            dict with overall workflow result
        """
        # Validate user exists before creating the event to avoid
        # foreign key constraint violations with non-existent user IDs.
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            # Create a minimal failed event without a target_user reference
            workflow_event = cls._create_event(
                workflow_type="user_onboarding",
                transaction_id=transaction_id,
                target_user_id=None,
            )
            cls._fail_event(workflow_event, f"User {user_id} not found")
            return {"success": False, "error": "User not found"}

        workflow_event = cls._create_event(
            workflow_type="user_onboarding",
            transaction_id=transaction_id,
            target_user_id=user_id,
        )

        context = {
            "user": user,
            "workflow_event": workflow_event,
            "transaction_id": transaction_id,
        }

        # Define the workflow steps
        steps = [
            ("save_data", cls._step_save_data),
            ("send_welcome_email", cls._step_send_welcome_email),
            ("send_sms", cls._step_send_sms),
            ("notify_admin", cls._step_notify_admin),
            ("mark_onboarded", cls._step_mark_onboarded),
        ]

        result = cls._execute_steps(context, steps)

        # Update the workflow event status
        cls._finalize_event(workflow_event, result)

        return result

    @classmethod
    def run_notification_workflow(
        cls,
        user_id: int,
        transaction_id: str,
        payload: dict,
    ) -> dict:
        """
        Execute a notification workflow.

        Payload can contain:
            - email_subject, email_body
            - sms_message
            - notify_admin (bool)
        """
        # Validate user exists before creating the event to avoid
        # foreign key constraint violations with non-existent user IDs.
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            workflow_event = cls._create_event(
                workflow_type="notification",
                transaction_id=transaction_id,
                target_user_id=None,
                payload=payload,
            )
            cls._fail_event(workflow_event, f"User {user_id} not found")
            return {"success": False, "error": "User not found"}

        workflow_event = cls._create_event(
            workflow_type="notification",
            transaction_id=transaction_id,
            target_user_id=user_id,
            payload=payload,
        )

        context = {
            "user": user,
            "workflow_event": workflow_event,
            "transaction_id": transaction_id,
            "payload": payload,
        }

        steps = []

        if payload.get("email_subject"):
            steps.append(("send_email", cls._step_send_notification_email))

        if payload.get("sms_message"):
            steps.append(("send_sms_notification", cls._step_send_notification_sms))

        if payload.get("notify_admin", False):
            steps.append(("notify_admin", cls._step_notify_admin_generic))

        if not steps:
            cls._log_step(
                workflow_event,
                action="noop",
                message="No actionable steps in notification payload",
                success=True,
                duration_ms=0,
            )
            cls._complete_event(workflow_event)
            return {"success": True, "message": "No steps to execute"}

        result = cls._execute_steps(context, steps)
        cls._finalize_event(workflow_event, result)
        return result

    # ------------------------------------------------------------------
    # Internal step execution
    # ------------------------------------------------------------------

    @classmethod
    def _execute_steps(cls, context, steps):
        """Execute a list of steps sequentially."""
        overall_success = True
        step_results = []

        for step_name, step_func in steps:
            logger.info(
                "Executing step '%s' (tx=%s)",
                step_name,
                context["transaction_id"],
            )

            step_result = cls._execute_step_with_retry(
                context, step_name, step_func
            )
            step_results.append({step_name: step_result})

            if not step_result["success"]:
                overall_success = False
                # Continue with remaining steps (don't break)
                # so we get partial completion visibility

        return {
            "success": overall_success,
            "steps": step_results,
        }

    @classmethod
    def _execute_step_with_retry(cls, context, step_name, step_func):
        """
        Execute a single step with retry logic (exponential backoff).
        """
        last_exception = None

        for attempt in range(1, cls.MAX_RETRIES + 1):
            try:
                result = step_func(context)
                if result.get("success"):
                    return result

                # Step returned failure — retry if attempts remain
                last_exception = result.get("message", "Unknown error")

            except Exception as exc:
                last_exception = str(exc)
                logger.warning(
                    "Step '%s' attempt %d/%d failed: %s",
                    step_name,
                    attempt,
                    cls.MAX_RETRIES,
                    exc,
                )

            if attempt < cls.MAX_RETRIES:
                wait = cls.RETRY_BACKOFF ** attempt
                logger.info(
                    "Retrying step '%s' in %ds (attempt %d/%d)...",
                    step_name,
                    wait,
                    attempt + 1,
                    cls.MAX_RETRIES,
                )
                time.sleep(wait)

        # All retries exhausted
        error_msg = (
            f"Step '{step_name}' failed after {cls.MAX_RETRIES} attempts: "
            f"{last_exception}"
        )
        logger.error(error_msg)

        cls._log_step(
            context["workflow_event"],
            action=step_name,
            message=error_msg,
            success=False,
            duration_ms=0,
            details={"attempts": cls.MAX_RETRIES, "last_error": last_exception},
        )

        return {"success": False, "message": error_msg, "duration_ms": 0}

    # ------------------------------------------------------------------
    # Individual workflow steps
    # ------------------------------------------------------------------

    @staticmethod
    def _step_save_data(context):
        """Step 1: Save user data (already done — just log it)."""
        user = context["user"]
        return {
            "success": True,
            "message": f"User {user.username} data saved",
            "duration_ms": 0,
        }

    @staticmethod
    def _step_send_welcome_email(context):
        """Step 2: Send welcome email."""
        user = context["user"]
        result = EmailService.send_welcome_email(
            user_email=user.email,
            username=user.username,
        )
        WorkflowEngine._log_step(
            context["workflow_event"],
            action="send_email",
            message=result["message"],
            success=result["success"],
            duration_ms=result["duration_ms"],
            details={"email": user.email, "type": "welcome"},
        )
        return result

    @staticmethod
    def _step_send_sms(context):
        """Step 3: Send SMS notification."""
        user = context["user"]
        if not user.phone_number:
            msg = f"No phone number for user {user.username}, skipping SMS"
            logger.info(msg)
            WorkflowEngine._log_step(
                context["workflow_event"],
                action="send_sms",
                message=msg,
                success=True,
                duration_ms=0,
                details={"skipped": True, "reason": "no_phone"},
            )
            return {"success": True, "message": msg, "duration_ms": 0}

        result = SMSService.send_sms(
            phone_number=user.phone_number,
            message=f"Welcome to SmartOps, {user.username}! Your account is ready.",
        )
        WorkflowEngine._log_step(
            context["workflow_event"],
            action="send_sms",
            message=result["message"],
            success=result["success"],
            duration_ms=result["duration_ms"],
            details={"phone": user.phone_number},
        )
        return result

    @staticmethod
    def _step_notify_admin(context):
        """Step 4: Notify admin about new user."""
        user = context["user"]
        result = AdminNotifier.notify_new_user_registration(
            user_info={
                "username": user.username,
                "email": user.email,
                "full_name": user.get_full_name(),
                "company": user.company,
                "role": user.role,
            }
        )
        WorkflowEngine._log_step(
            context["workflow_event"],
            action="notify_admin",
            message=result["message"],
            success=result["success"],
            duration_ms=result["duration_ms"],
            details={"admin_email": AdminNotifier.ADMIN_EMAIL},
        )
        return result

    @staticmethod
    def _step_mark_onboarded(context):
        """Step 5: Mark user as onboarded."""
        user = context["user"]
        user.is_onboarded = True
        user.save(update_fields=["is_onboarded"])

        msg = f"User {user.username} marked as onboarded"
        logger.info(msg)

        WorkflowEngine._log_step(
            context["workflow_event"],
            action="update_record",
            message=msg,
            success=True,
            duration_ms=0,
            details={"is_onboarded": True},
        )
        return {"success": True, "message": msg, "duration_ms": 0}

    @staticmethod
    def _step_send_notification_email(context):
        """Send a notification email (from payload)."""
        user = context["user"]
        payload = context.get("payload", {})
        result = EmailService.send_notification_email(
            recipient_email=user.email,
            subject=payload.get("email_subject", "Notification"),
            body=payload.get("email_body", ""),
        )
        WorkflowEngine._log_step(
            context["workflow_event"],
            action="send_email",
            message=result["message"],
            success=result["success"],
            duration_ms=result["duration_ms"],
            details={"email": user.email, "type": "notification"},
        )
        return result

    @staticmethod
    def _step_send_notification_sms(context):
        """Send a notification SMS (from payload)."""
        user = context["user"]
        payload = context.get("payload", {})
        if not user.phone_number:
            msg = f"No phone number, skipping SMS"
            WorkflowEngine._log_step(
                context["workflow_event"],
                action="send_sms",
                message=msg,
                success=True,
                duration_ms=0,
                details={"skipped": True},
            )
            return {"success": True, "message": msg, "duration_ms": 0}

        result = SMSService.send_sms(
            phone_number=user.phone_number,
            message=payload.get("sms_message", ""),
        )
        WorkflowEngine._log_step(
            context["workflow_event"],
            action="send_sms",
            message=result["message"],
            success=result["success"],
            duration_ms=result["duration_ms"],
            details={"phone": user.phone_number},
        )
        return result

    @staticmethod
    def _step_notify_admin_generic(context):
        """Generic admin notification step."""
        user = context["user"]
        payload = context.get("payload", {})
        result = AdminNotifier.notify_new_user_registration(
            user_info={
                "username": user.username,
                "email": user.email,
                "full_name": user.get_full_name(),
                "company": user.company,
                "role": user.role,
                "message": payload.get("admin_message", ""),
            }
        )
        WorkflowEngine._log_step(
            context["workflow_event"],
            action="notify_admin",
            message=result["message"],
            success=result["success"],
            duration_ms=result["duration_ms"],
        )
        return result

    # ------------------------------------------------------------------
    # Workflow event management
    # ------------------------------------------------------------------

    @staticmethod
    def _create_event(
        workflow_type: str,
        transaction_id: str,
        target_user_id: int = None,
        payload: dict = None,
    ) -> WorkflowEvent:
        """Create a new WorkflowEvent record."""
        event = WorkflowEvent.objects.create(
            workflow_type=workflow_type,
            status=WorkflowEvent.Status.RUNNING,
            target_user_id=target_user_id,
            transaction_id=transaction_id,
            payload=payload or {},
            started_at=timezone.now(),
        )
        logger.info(
            "WorkflowEvent created: %s (tx=%s)",
            event.event_id,
            transaction_id,
        )
        return event

    @staticmethod
    def _log_step(
        workflow_event,
        action: str,
        message: str,
        success: bool,
        duration_ms: int,
        details: dict = None,
    ):
        """Create an AutomationLog entry for a workflow step."""
        AutomationLog.objects.create(
            workflow_event=workflow_event,
            action=action,
            log_level=AutomationLog.LogLevel.INFO if success else AutomationLog.LogLevel.ERROR,
            message=message,
            details=details or {},
            success=success,
            duration_ms=duration_ms,
        )

    @staticmethod
    def _finalize_event(workflow_event: WorkflowEvent, result: dict):
        """Set the final status of a workflow event based on results."""
        if result["success"]:
            workflow_event.status = WorkflowEvent.Status.COMPLETED
        else:
            # Check if any steps succeeded
            steps = result.get("steps", [])
            any_success = any(
                s.get(list(s.keys())[0], {}).get("success")
                for s in steps
            )
            workflow_event.status = (
                WorkflowEvent.Status.PARTIALLY_COMPLETED
                if any_success
                else WorkflowEvent.Status.FAILED
            )

        workflow_event.result = result
        workflow_event.completed_at = timezone.now()
        workflow_event.save(update_fields=["status", "result", "completed_at"])

        logger.info(
            "WorkflowEvent %s finalized as %s",
            workflow_event.event_id,
            workflow_event.status,
        )

    @staticmethod
    def _fail_event(workflow_event: WorkflowEvent, error_message: str):
        """Mark a workflow event as failed."""
        workflow_event.status = WorkflowEvent.Status.FAILED
        workflow_event.error_message = error_message
        workflow_event.completed_at = timezone.now()
        workflow_event.save(update_fields=["status", "error_message", "completed_at"])
        logger.error("WorkflowEvent %s failed: %s", workflow_event.event_id, error_message)

    @staticmethod
    def _complete_event(workflow_event: WorkflowEvent):
        """Mark a workflow event as completed."""
        workflow_event.status = WorkflowEvent.Status.COMPLETED
        workflow_event.completed_at = timezone.now()
        workflow_event.save(update_fields=["status", "completed_at"])

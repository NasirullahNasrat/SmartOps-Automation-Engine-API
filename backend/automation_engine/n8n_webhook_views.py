"""
External-facing webhook views for n8n integration.

These endpoints allow n8n to trigger actions inside SmartOps.
Authentication is handled via a shared webhook secret so that
n8n can call these without a user session.
"""
import hashlib
import hmac
import logging
import time
import uuid

from django.conf import settings
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from workflows.models import WorkflowEvent, AutomationLog
from .tasks import run_onboarding_workflow, run_notification_workflow
from .serializers import (
    N8NIncomingWorkflowSerializer,
    N8NIncomingEventSerializer,
)

logger = logging.getLogger(__name__)


class N8NWebhookAuthentication(permissions.BasePermission):
    """
    Validates that the incoming n8n request includes a valid shared secret.

    The n8n instance must send the header:
        X-Webhook-Secret: <N8N_WEBHOOK_SECRET>

    Configure N8N_WEBHOOK_SECRET in Django settings.
    If the secret is not configured, the endpoint is disabled.
    """

    def has_permission(self, request, view):
        expected_secret = getattr(settings, "N8N_WEBHOOK_SECRET", "")
        if not expected_secret:
            logger.warning("N8N_WEBHOOK_SECRET is not configured — n8n webhooks disabled")
            return False

        received_secret = request.META.get("HTTP_X_WEBHOOK_SECRET", "")
        if not received_secret:
            logger.warning("n8n webhook called without X-Webhook-Secret header")
            return False

        # Constant-time comparison to prevent timing attacks
        return hmac.compare_digest(received_secret, expected_secret)


class N8NIncomingWorkflowView(APIView):
    """
    POST /api/webhooks/n8n/trigger-workflow/

    n8n calls this endpoint to trigger a SmartOps workflow.

    Headers:
        X-Webhook-Secret: <shared secret>
    """
    permission_classes = [N8NWebhookAuthentication]
    serializer_class = N8NIncomingWorkflowSerializer

    @extend_schema(
        request=N8NIncomingWorkflowSerializer,
        responses={
            202: OpenApiResponse(description="Workflow triggered successfully."),
            400: OpenApiResponse(description="Bad request — missing or invalid fields."),
            403: OpenApiResponse(description="Forbidden — invalid or missing webhook secret."),
        },
    )
    def post(self, request, *args, **kwargs):
        workflow_type = request.data.get("workflow_type", "").strip()
        target_user_id = request.data.get("target_user_id")
        payload = request.data.get("payload", {})
        transaction_id = str(uuid.uuid4())

        if not workflow_type:
            return Response(
                {"success": False, "detail": "The 'workflow_type' field is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if workflow_type == "user_onboarding":
            task = run_onboarding_workflow.delay(
                user_id=target_user_id,
                transaction_id=transaction_id,
            )
            message = "Onboarding workflow triggered via n8n"

        elif workflow_type == "notification":
            task = run_notification_workflow.delay(
                user_id=target_user_id,
                transaction_id=transaction_id,
                payload=payload,
            )
            message = "Notification workflow triggered via n8n"

        else:
            return Response(
                {"success": False, "detail": f"Unsupported workflow type: {workflow_type}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        logger.info(
            "n8n triggered workflow: %s (tx=%s, task=%s)",
            workflow_type,
            transaction_id,
            task.id,
        )

        return Response(
            {
                "success": True,
                "message": message,
                "transaction_id": transaction_id,
                "task_id": task.id,
                "workflow_type": workflow_type,
            },
            status=status.HTTP_202_ACCEPTED,
        )


class N8NIncomingEventView(APIView):
    """
    POST /api/webhooks/n8n/event/

    n8n calls this endpoint to log an external event into SmartOps.
    This is useful when n8n performs an action (e.g., creates a Jira ticket,
    sends a Slack message) and wants SmartOps to record it.

    Headers:
        X-Webhook-Secret: <shared secret>
    """
    permission_classes = [N8NWebhookAuthentication]
    serializer_class = N8NIncomingEventSerializer

    @extend_schema(
        request=N8NIncomingEventSerializer,
        responses={
            201: OpenApiResponse(description="Event logged successfully."),
            400: OpenApiResponse(description="Bad request — missing or invalid fields."),
            403: OpenApiResponse(description="Forbidden — invalid or missing webhook secret."),
        },
    )
    def post(self, request, *args, **kwargs):
        event_type = request.data.get("event_type", "").strip()
        message = request.data.get("message", "").strip()
        details = request.data.get("details", {})
        success = request.data.get("success", True)
        workflow_event_id = request.data.get("workflow_event_id")

        if not event_type:
            return Response(
                {"success": False, "detail": "The 'event_type' field is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not message:
            return Response(
                {"success": False, "detail": "The 'message' field is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Map common n8n event types to AutomationLog actions
        action_map = {
            "jira_ticket_created": "external_api_call",
            "slack_message_sent": "notify_admin",
            "email_sent": "send_email",
            "data_saved": "save_data",
            "record_updated": "update_record",
            "webhook_received": "custom",
        }
        action = action_map.get(event_type, "custom")

        # Find the associated workflow event if provided
        workflow_event = None
        if workflow_event_id:
            try:
                workflow_event = WorkflowEvent.objects.get(event_id=workflow_event_id)
            except (WorkflowEvent.DoesNotExist, ValueError):
                logger.warning("n8n event references unknown workflow_event_id: %s", workflow_event_id)

        log_entry = AutomationLog.objects.create(
            workflow_event=workflow_event,
            action=action,
            log_level=AutomationLog.LogLevel.INFO if success else AutomationLog.LogLevel.ERROR,
            message=message,
            details={
                "source": "n8n",
                "event_type": event_type,
                **details,
            },
            success=success,
            duration_ms=0,
        )

        logger.info(
            "n8n event logged: %s (log_id=%s, success=%s)",
            event_type,
            log_entry.log_id,
            success,
        )

        return Response(
            {
                "success": True,
                "log_id": str(log_entry.log_id),
                "message": f"Event '{event_type}' logged successfully",
            },
            status=status.HTTP_201_CREATED,
        )

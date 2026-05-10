"""
Views for the automation_engine app.

Provides:
    - AutomationRootView: Root endpoint listing available automation actions
    - TriggerWorkflowView: Manually trigger a workflow
    - AnalyzeMessageView: AI-powered message analysis
    - EmailSummarizeView: AI-powered email summarization
    - N8NWebhookTriggerView: Trigger n8n workflows
"""
import json
import logging
import uuid
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.reverse import reverse
from rest_framework.views import APIView

from workflows.serializers import WorkflowEventCreateSerializer
from .tasks import run_onboarding_workflow, run_notification_workflow
from .ai_service import WorkflowAnalyzer, EmailSummarizer
from .n8n_service import N8NWorkflowTrigger
from .serializers import (
    AnalyzeMessageSerializer,
    AnalyzeMessageResponseSerializer,
    EmailSummarizeSerializer,
    EmailSummaryResponseSerializer,
    N8NWebhookTriggerSerializer,
    N8NWebhookTriggerResponseSerializer,
)

logger = logging.getLogger(__name__)


class AutomationRootView(APIView):
    """
    GET /api/automation/

    Returns available automation endpoints and their descriptions.
    """
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        description="List all available automation endpoints and their descriptions.",
        responses={
            200: OpenApiResponse(description="Available automation endpoints listing."),
        },
    )
    def get(self, request, *args, **kwargs):
        return Response(
            {
                "service": "SmartOps Automation Engine",
                "version": "1.0.0",
                "endpoints": {
                    "trigger_workflow": {
                        "url": reverse("trigger-workflow", request=request),
                        "method": "POST",
                        "description": "Manually trigger a workflow (onboarding or notification)",
                    },
                    "analyze_message": {
                        "url": reverse("analyze-message", request=request),
                        "method": "POST",
                        "description": "AI-powered message analysis — returns sentiment, urgency, suggested response, category",
                    },
                    "summarize_email": {
                        "url": reverse("summarize-email", request=request),
                        "method": "POST",
                        "description": "AI-powered email summarization — extracts summary, tasks, key points, priority",
                    },
                    "trigger_n8n": {
                        "url": reverse("trigger-n8n", request=request),
                        "method": "POST",
                        "description": "Trigger an n8n workflow via webhook",
                    },
                },
            }
        )


class TriggerWorkflowView(generics.CreateAPIView):
    """
    POST /api/automation/trigger/

    Manually trigger a workflow.

    Request body:
    {
        "workflow_type": "user_onboarding | notification",
        "target_user_id": 1,
        "payload": { ... }
    }

    For notification workflows, payload can include:
        - email_subject, email_body
        - sms_message
        - notify_admin (bool)
    """
    serializer_class = WorkflowEventCreateSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        workflow_type = serializer.validated_data["workflow_type"]
        target_user_id = serializer.validated_data.get("target_user_id")
        payload = serializer.validated_data.get("payload", {})
        transaction_id = str(uuid.uuid4())

        if workflow_type == "user_onboarding":
            task = run_onboarding_workflow.delay(
                user_id=target_user_id or request.user.id,
                transaction_id=transaction_id,
            )
            message = "Onboarding workflow triggered"

        elif workflow_type == "notification":
            task = run_notification_workflow.delay(
                user_id=target_user_id or request.user.id,
                transaction_id=transaction_id,
                payload=payload,
            )
            message = "Notification workflow triggered"

        else:
            return Response(
                {"error": True, "detail": f"Unsupported workflow type: {workflow_type}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "message": message,
                "transaction_id": transaction_id,
                "task_id": task.id,
                "workflow_type": workflow_type,
            },
            status=status.HTTP_202_ACCEPTED,
        )


# ---------------------------------------------------------------------------
# AI Workflow Analyzer
# ---------------------------------------------------------------------------

class AnalyzeMessageView(APIView):
    """
    POST /api/automation/analyze/

    AI-powered message analysis. Takes a message and returns:
        - sentiment: positive | negative | neutral | frustrated
        - urgency: low | medium | high | critical
        - suggested_response: A recommended reply or action
        - category: order_issue | billing | support | feedback | general | urgent_escalation
    """
    permission_classes = [permissions.AllowAny]
    serializer_class = AnalyzeMessageSerializer

    @extend_schema(
        request=AnalyzeMessageSerializer,
        responses={
            200: AnalyzeMessageResponseSerializer,
            400: OpenApiResponse(description="Bad request — missing or invalid 'message' field."),
            500: OpenApiResponse(description="Analysis failed due to an internal error."),
        },
    )
    def post(self, request, *args, **kwargs):
        message = request.data.get("message", "").strip()
        if not message:
            return Response(
                {"error": True, "detail": "The 'message' field is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(message) > 10000:
            return Response(
                {"error": True, "detail": "Message must be 10,000 characters or fewer."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            analyzer = WorkflowAnalyzer()
            result = analyzer.analyze(message)
            return Response(
                {
                    "sentiment": result.sentiment,
                    "urgency": result.urgency,
                    "suggested_response": result.suggested_response,
                    "category": result.category,
                    "confidence": result.confidence,
                },
                status=status.HTTP_200_OK,
            )
        except Exception as exc:
            logger.exception("Message analysis failed")
            return Response(
                {
                    "error": True,
                    "detail": f"Analysis failed: {exc}",
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# ---------------------------------------------------------------------------
# AI Email Summarizer
# ---------------------------------------------------------------------------

class EmailSummarizeView(APIView):
    """
    POST /api/automation/summarize-email/

    AI-powered email summarization. Ingests an email and returns:
        - subject: Generated subject line
        - summary: 2-3 sentence summary
        - extracted_tasks: List of actionable tasks
        - key_points: List of key points
        - priority: low | normal | high | critical
        - suggested_labels: Suggested categorization labels
    """
    permission_classes = [permissions.AllowAny]
    serializer_class = EmailSummarizeSerializer

    @extend_schema(
        request=EmailSummarizeSerializer,
        responses={
            200: EmailSummaryResponseSerializer,
            400: OpenApiResponse(description="Bad request — missing or invalid 'body' field."),
            500: OpenApiResponse(description="Summarization failed due to an internal error."),
        },
    )
    def post(self, request, *args, **kwargs):
        body = request.data.get("body", "").strip()
        if not body:
            return Response(
                {"error": True, "detail": "The 'body' field is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(body) > 50000:
            return Response(
                {"error": True, "detail": "Email body must be 50,000 characters or fewer."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        subject = request.data.get("subject", "").strip()

        try:
            summarizer = EmailSummarizer()
            result = summarizer.summarize(
                email_content=body,
                email_subject=subject,
            )
            return Response(
                {
                    "subject": result.subject,
                    "summary": result.summary,
                    "extracted_tasks": result.extracted_tasks,
                    "key_points": result.key_points,
                    "priority": result.priority,
                    "suggested_labels": result.suggested_labels,
                },
                status=status.HTTP_200_OK,
            )
        except Exception as exc:
            logger.exception("Email summarization failed")
            return Response(
                {
                    "error": True,
                    "detail": f"Summarization failed: {exc}",
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# ---------------------------------------------------------------------------
# n8n Integration
# ---------------------------------------------------------------------------

class N8NWebhookTriggerView(APIView):
    """
    POST /api/automation/trigger-n8n/

    Trigger an n8n workflow via webhook. Sends an event to the configured
    n8n instance which can then orchestrate external actions (Slack, Jira,
    Google Sheets, PagerDuty, etc.).
    """
    permission_classes = [permissions.AllowAny]
    serializer_class = N8NWebhookTriggerSerializer

    @extend_schema(
        request=N8NWebhookTriggerSerializer,
        responses={
            200: N8NWebhookTriggerResponseSerializer,
            400: OpenApiResponse(description="Bad request — missing or invalid fields."),
            500: OpenApiResponse(description="n8n webhook call failed."),
            502: OpenApiResponse(description="n8n returned an error response."),
        },
    )
    def post(self, request, *args, **kwargs):
        event_type = request.data.get("event_type", "").strip()
        payload = request.data.get("payload", {})

        if not event_type:
            return Response(
                {"error": True, "detail": "The 'event_type' field is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not isinstance(payload, dict):
            return Response(
                {"error": True, "detail": "The 'payload' field must be a JSON object."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            trigger = N8NWorkflowTrigger()
            result = trigger.trigger_custom_webhook(
                event_type=event_type,
                payload=payload,
            )
            status_code = status.HTTP_200_OK if result["success"] else status.HTTP_502_BAD_GATEWAY
            return Response(result, status=status_code)
        except Exception as exc:
            logger.exception("n8n webhook trigger failed")
            return Response(
                {
                    "success": False,
                    "status_code": 0,
                    "response": str(exc),
                    "duration_ms": 0,
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

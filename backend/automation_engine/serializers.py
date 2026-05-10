"""
Serializers for the automation_engine app.

Provides request/response serializers for:
    - Message analysis (WorkflowAnalyzer)
    - Email summarization (EmailSummarizer)
    - n8n webhook triggering
    - n8n incoming webhook events
"""
from rest_framework import serializers


# ---------------------------------------------------------------------------
# AI Analysis
# ---------------------------------------------------------------------------

class AnalyzeMessageSerializer(serializers.Serializer):
    """Request serializer for AI-powered message analysis."""
    message = serializers.CharField(
        required=True,
        max_length=10000,
        help_text="The message text to analyze for sentiment, urgency, and category.",
    )


class AnalyzeMessageResponseSerializer(serializers.Serializer):
    """Response serializer for AI-powered message analysis."""
    sentiment = serializers.ChoiceField(
        choices=["positive", "negative", "neutral", "frustrated"],
        help_text="Detected sentiment of the message.",
    )
    urgency = serializers.ChoiceField(
        choices=["low", "medium", "high", "critical"],
        help_text="Detected urgency level.",
    )
    suggested_response = serializers.CharField(
        help_text="A recommended reply or action based on the analysis.",
    )
    category = serializers.ChoiceField(
        choices=["order_issue", "billing", "support", "feedback", "general", "urgent_escalation"],
        help_text="Categorization of the message.",
    )
    confidence = serializers.FloatField(
        help_text="Confidence score of the analysis (0.0 to 1.0).",
    )


# ---------------------------------------------------------------------------
# Email Summarization
# ---------------------------------------------------------------------------

class EmailSummarizeSerializer(serializers.Serializer):
    """Request serializer for AI-powered email summarization."""
    subject = serializers.CharField(
        required=False,
        allow_blank=True,
        default="",
        max_length=500,
        help_text="Optional email subject line for context.",
    )
    body = serializers.CharField(
        required=True,
        max_length=50000,
        help_text="Full email body content to summarize.",
    )


class EmailSummaryResponseSerializer(serializers.Serializer):
    """Response serializer for AI-powered email summarization."""
    subject = serializers.CharField(help_text="Generated or original subject line.")
    summary = serializers.CharField(help_text="2-3 sentence summary of the email.")
    extracted_tasks = serializers.ListField(
        child=serializers.CharField(),
        help_text="List of actionable tasks extracted from the email.",
    )
    key_points = serializers.ListField(
        child=serializers.CharField(),
        help_text="List of key points identified in the email.",
    )
    priority = serializers.ChoiceField(
        choices=["low", "normal", "high", "critical"],
        help_text="Assigned priority level.",
    )
    suggested_labels = serializers.ListField(
        child=serializers.CharField(),
        help_text="Suggested categorization labels.",
    )


# ---------------------------------------------------------------------------
# n8n Integration
# ---------------------------------------------------------------------------

class N8NWebhookTriggerSerializer(serializers.Serializer):
    """Request serializer for triggering an n8n workflow."""
    event_type = serializers.ChoiceField(
        choices=["user_onboarding", "notification", "custom_event"],
        required=True,
        help_text="Type of event to send to n8n.",
    )
    payload = serializers.JSONField(
        default=dict,
        required=False,
        help_text="Arbitrary data payload to send to n8n.",
    )


class N8NWebhookTriggerResponseSerializer(serializers.Serializer):
    """Response serializer for n8n webhook trigger."""
    success = serializers.BooleanField(help_text="Whether the n8n webhook call succeeded.")
    status_code = serializers.IntegerField(help_text="HTTP status code from n8n.")
    response = serializers.JSONField(help_text="Response data from n8n.", default=dict)
    duration_ms = serializers.IntegerField(help_text="Duration of the n8n call in milliseconds.")


# ---------------------------------------------------------------------------
# n8n Incoming Webhooks (n8n → SmartOps)
# ---------------------------------------------------------------------------

class N8NIncomingWorkflowSerializer(serializers.Serializer):
    """Request serializer for n8n triggering a SmartOps workflow."""
    workflow_type = serializers.ChoiceField(
        choices=["user_onboarding", "notification"],
        required=True,
        help_text="Type of workflow to trigger.",
    )
    target_user_id = serializers.IntegerField(
        required=False,
        allow_null=True,
        help_text="ID of the target user for the workflow.",
    )
    payload = serializers.JSONField(
        default=dict,
        required=False,
        help_text="Additional payload data for the workflow.",
    )


class N8NIncomingEventSerializer(serializers.Serializer):
    """Request serializer for n8n logging an external event."""
    event_type = serializers.CharField(
        required=True,
        max_length=100,
        help_text="Type of external event (e.g., jira_ticket_created, slack_message_sent).",
    )
    workflow_event_id = serializers.UUIDField(
        required=False,
        allow_null=True,
        help_text="Optional UUID to associate this event with an existing workflow event.",
    )
    message = serializers.CharField(
        required=True,
        max_length=2000,
        help_text="Description of what happened.",
    )
    details = serializers.JSONField(
        default=dict,
        required=False,
        help_text="Additional structured data about the event.",
    )
    success = serializers.BooleanField(
        default=True,
        required=False,
        help_text="Whether the external action was successful.",
    )

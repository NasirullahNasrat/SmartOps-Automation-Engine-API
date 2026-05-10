"""
Models for the workflows app.

Tracks workflow events and automation logs for the entire system.
"""
import uuid
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class WorkflowEvent(models.Model):
    """
    Represents a workflow event in the system.

    Each time a workflow is triggered (e.g., user onboarding),
    a WorkflowEvent is created to track its lifecycle.
    """

    class WorkflowType(models.TextChoices):
        USER_ONBOARDING = "user_onboarding", _("User Onboarding")
        NOTIFICATION = "notification", _("Notification")
        REPORTING = "reporting", _("Reporting")
        CUSTOM = "custom", _("Custom")

    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        RUNNING = "running", _("Running")
        COMPLETED = "completed", _("Completed")
        FAILED = "failed", _("Failed")
        PARTIALLY_COMPLETED = "partially_completed", _("Partially Completed")

    event_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name=_("Event ID"),
    )
    workflow_type = models.CharField(
        max_length=50,
        choices=WorkflowType.choices,
        verbose_name=_("Workflow Type"),
    )
    status = models.CharField(
        max_length=25,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
        verbose_name=_("Status"),
    )
    triggered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="triggered_events",
        verbose_name=_("Triggered By"),
    )
    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="workflow_events",
        verbose_name=_("Target User"),
        help_text=_("The user this workflow event is about."),
    )
    transaction_id = models.CharField(
        max_length=128,
        unique=True,
        verbose_name=_("Transaction ID"),
        help_text=_("Unique identifier for correlating all steps in this workflow run."),
    )
    payload = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Payload"),
        help_text=_("Input data for the workflow."),
    )
    result = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Result"),
        help_text=_("Output data produced by the workflow."),
    )
    error_message = models.TextField(
        blank=True,
        default="",
        verbose_name=_("Error Message"),
    )
    started_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Started At"),
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Completed At"),
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Created At"),
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Updated At"),
    )

    class Meta:
        verbose_name = _("Workflow Event")
        verbose_name_plural = _("Workflow Events")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["workflow_type", "status"]),
            models.Index(fields=["transaction_id"]),
        ]

    def __str__(self):
        return f"{self.workflow_type} [{self.status}] (tx={self.transaction_id[:8]}...)"


class AutomationLog(models.Model):
    """
    Immutable audit log for every action performed by the automation engine.

    Each step in a workflow (e.g., "send_welcome_email", "send_sms",
    "notify_admin") produces one AutomationLog entry.
    """

    class Action(models.TextChoices):
        SEND_EMAIL = "send_email", _("Send Email")
        SEND_SMS = "send_sms", _("Send SMS")
        NOTIFY_ADMIN = "notify_admin", _("Notify Admin")
        SAVE_DATA = "save_data", _("Save Data")
        UPDATE_RECORD = "update_record", _("Update Record")
        EXTERNAL_API_CALL = "external_api_call", _("External API Call")
        CUSTOM = "custom", _("Custom")

    class LogLevel(models.TextChoices):
        INFO = "info", _("Info")
        WARNING = "warning", _("Warning")
        ERROR = "error", _("Error")
        DEBUG = "debug", _("Debug")

    log_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name=_("Log ID"),
    )
    workflow_event = models.ForeignKey(
        WorkflowEvent,
        on_delete=models.CASCADE,
        related_name="logs",
        verbose_name=_("Workflow Event"),
    )
    action = models.CharField(
        max_length=50,
        choices=Action.choices,
        verbose_name=_("Action"),
    )
    log_level = models.CharField(
        max_length=10,
        choices=LogLevel.choices,
        default=LogLevel.INFO,
        verbose_name=_("Log Level"),
    )
    message = models.TextField(
        verbose_name=_("Message"),
    )
    details = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Details"),
        help_text=_("Additional structured data about this log entry."),
    )
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="automation_logs",
        verbose_name=_("Performed By"),
    )
    success = models.BooleanField(
        default=True,
        verbose_name=_("Success"),
    )
    duration_ms = models.IntegerField(
        null=True,
        blank=True,
        verbose_name=_("Duration (ms)"),
        help_text=_("How long this action took, in milliseconds."),
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        verbose_name=_("Created At"),
    )

    class Meta:
        verbose_name = _("Automation Log")
        verbose_name_plural = _("Automation Logs")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["action", "success"]),
            models.Index(fields=["workflow_event", "action"]),
        ]

    def __str__(self):
        return f"{self.action} [{self.log_level}] — {self.message[:60]}"

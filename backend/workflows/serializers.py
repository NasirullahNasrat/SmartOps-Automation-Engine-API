"""
Serializers for the workflows app.
"""
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from .models import WorkflowEvent, AutomationLog


class WorkflowEventSerializer(serializers.ModelSerializer):
    """Serializer for WorkflowEvent — used for listing and detail views."""

    triggered_by_name = serializers.SerializerMethodField()
    target_user_name = serializers.SerializerMethodField()
    log_count = serializers.SerializerMethodField()

    class Meta:
        model = WorkflowEvent
        fields = [
            "event_id",
            "workflow_type",
            "status",
            "triggered_by",
            "triggered_by_name",
            "target_user",
            "target_user_name",
            "transaction_id",
            "payload",
            "result",
            "error_message",
            "started_at",
            "completed_at",
            "created_at",
            "updated_at",
            "log_count",
        ]
        read_only_fields = fields

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_triggered_by_name(self, obj):
        if obj.triggered_by:
            return obj.triggered_by.get_full_name() or obj.triggered_by.username
        return None

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_target_user_name(self, obj):
        if obj.target_user:
            return obj.target_user.get_full_name() or obj.target_user.username
        return None

    @extend_schema_field(serializers.IntegerField())
    def get_log_count(self, obj):
        return obj.logs.count()


class WorkflowEventCreateSerializer(serializers.Serializer):
    """
    Serializer for triggering a workflow manually.

    Accepts a workflow_type and optional payload.
    """
    workflow_type = serializers.ChoiceField(
        choices=WorkflowEvent.WorkflowType.choices,
    )
    target_user_id = serializers.IntegerField(required=False, allow_null=True)
    payload = serializers.JSONField(default=dict, required=False)


class AutomationLogSerializer(serializers.ModelSerializer):
    """Serializer for AutomationLog entries."""

    performed_by_name = serializers.SerializerMethodField()

    class Meta:
        model = AutomationLog
        fields = [
            "log_id",
            "workflow_event",
            "action",
            "log_level",
            "message",
            "details",
            "performed_by",
            "performed_by_name",
            "success",
            "duration_ms",
            "created_at",
        ]
        read_only_fields = fields

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_performed_by_name(self, obj):
        if obj.performed_by:
            return obj.performed_by.get_full_name() or obj.performed_by.username
        return None

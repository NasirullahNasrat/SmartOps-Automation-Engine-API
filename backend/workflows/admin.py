"""
Admin configuration for the workflows app.
"""
from django.contrib import admin
from .models import WorkflowEvent, AutomationLog


class AutomationLogInline(admin.TabularInline):
    model = AutomationLog
    extra = 0
    readonly_fields = [
        "log_id",
        "action",
        "log_level",
        "message",
        "success",
        "duration_ms",
        "created_at",
    ]
    can_delete = False
    max_num = 50


@admin.register(WorkflowEvent)
class WorkflowEventAdmin(admin.ModelAdmin):
    list_display = [
        "workflow_type",
        "status",
        "transaction_id_short",
        "triggered_by",
        "target_user",
        "created_at",
    ]
    list_filter = ["workflow_type", "status"]
    search_fields = ["transaction_id", "error_message"]
    readonly_fields = [
        "event_id",
        "transaction_id",
        "started_at",
        "completed_at",
        "created_at",
        "updated_at",
    ]
    inlines = [AutomationLogInline]

    def transaction_id_short(self, obj):
        return obj.transaction_id[:12] + "..." if len(obj.transaction_id) > 12 else obj.transaction_id
    transaction_id_short.short_description = "Transaction ID"


@admin.register(AutomationLog)
class AutomationLogAdmin(admin.ModelAdmin):
    list_display = [
        "action",
        "log_level",
        "success",
        "message_short",
        "workflow_event",
        "duration_ms",
        "created_at",
    ]
    list_filter = ["action", "log_level", "success"]
    search_fields = ["message"]
    readonly_fields = [
        "log_id",
        "created_at",
    ]

    def message_short(self, obj):
        return obj.message[:60] + "..." if len(obj.message) > 60 else obj.message
    message_short.short_description = "Message"

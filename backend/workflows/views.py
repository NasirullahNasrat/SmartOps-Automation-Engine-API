"""
Views for the workflows app.

Provides:
    - WorkflowEventListView: List workflow events (with filtering)
    - WorkflowEventDetailView: Retrieve a specific workflow event
    - AutomationLogListView: List automation logs (with filtering)
"""
from rest_framework import generics, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import WorkflowEvent, AutomationLog
from .serializers import (
    WorkflowEventSerializer,
    AutomationLogSerializer,
)


class WorkflowEventListView(generics.ListAPIView):
    """
    GET /api/workflows/events/

    List all workflow events. Supports filtering by:
    - workflow_type
    - status
    - transaction_id
    - created_at (date range via ?created_at__gte= and ?created_at__lte=)
    """
    queryset = WorkflowEvent.objects.select_related(
        "triggered_by", "target_user"
    ).prefetch_related("logs")
    serializer_class = WorkflowEventSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = {
        "workflow_type": ["exact"],
        "status": ["exact"],
        "transaction_id": ["exact"],
        "created_at": ["gte", "lte", "exact"],
    }
    search_fields = ["transaction_id", "workflow_type", "error_message"]
    ordering_fields = ["created_at", "started_at", "completed_at", "status"]
    ordering = ["-created_at"]


class WorkflowEventDetailView(generics.RetrieveAPIView):
    """
    GET /api/workflows/events/{event_id}/

    Retrieve a specific workflow event by its UUID.
    """
    queryset = WorkflowEvent.objects.select_related(
        "triggered_by", "target_user"
    ).prefetch_related("logs")
    serializer_class = WorkflowEventSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "event_id"


class AutomationLogListView(generics.ListAPIView):
    """
    GET /api/workflows/logs/

    List all automation logs. Supports filtering by:
    - action
    - log_level
    - success
    - workflow_event
    - created_at (date range)
    """
    queryset = AutomationLog.objects.select_related(
        "workflow_event", "performed_by"
    )
    serializer_class = AutomationLogSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = {
        "action": ["exact"],
        "log_level": ["exact"],
        "success": ["exact"],
        "workflow_event": ["exact"],
        "created_at": ["gte", "lte", "exact"],
    }
    search_fields = ["message", "action"]
    ordering_fields = ["created_at", "duration_ms", "log_level"]
    ordering = ["-created_at"]

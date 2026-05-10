"""
Analytics views for the SmartOps dashboard.

Provides aggregated data for:
    - Workflow status distribution
    - Workflow type distribution
    - Daily/weekly workflow counts
    - Recent activity timeline
    - AI insights summary
"""
from datetime import timedelta
from collections import Counter, defaultdict

from django.db.models import Count, Q, Sum
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import WorkflowEvent, AutomationLog


class DashboardStatsView(APIView):
    """
    GET /api/workflows/dashboard/stats/

    Returns aggregated statistics for the dashboard overview.
    """
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        description="Aggregated statistics for the dashboard overview.",
        responses={
            200: OpenApiResponse(description="Dashboard statistics retrieved successfully."),
        },
    )
    def get(self, request, *args, **kwargs):
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_ago = now - timedelta(days=7)

        # --- Workflow status distribution ---
        status_counts = (
            WorkflowEvent.objects
            .values("status")
            .annotate(count=Count("status"))
            .order_by("status")
        )
        status_distribution = {item["status"]: item["count"] for item in status_counts}

        # --- Workflow type distribution ---
        type_counts = (
            WorkflowEvent.objects
            .values("workflow_type")
            .annotate(count=Count("workflow_type"))
            .order_by("workflow_type")
        )
        type_distribution = {item["workflow_type"]: item["count"] for item in type_counts}

        # --- Today's activity ---
        today_events = WorkflowEvent.objects.filter(created_at__gte=today_start)
        today_count = today_events.count()
        today_success = today_events.filter(status=WorkflowEvent.Status.COMPLETED).count()
        today_failed = today_events.filter(
            Q(status=WorkflowEvent.Status.FAILED) |
            Q(status=WorkflowEvent.Status.PARTIALLY_COMPLETED)
        ).count()

        # --- Last 7 days trend ---
        daily_counts = (
            WorkflowEvent.objects
            .filter(created_at__gte=week_ago)
            .extra({"date": "date(created_at)"})
            .values("date")
            .annotate(count=Count("event_id"))
            .order_by("date")
        )
        daily_trend = [
            {"date": str(item["date"]), "count": item["count"]}
            for item in daily_counts
        ]

        # --- Recent events (last 10) ---
        recent_events = WorkflowEvent.objects.select_related(
            "triggered_by", "target_user"
        ).order_by("-created_at")[:10]

        recent = [
            {
                "event_id": str(e.event_id),
                "workflow_type": e.workflow_type,
                "status": e.status,
                "triggered_by": e.triggered_by.username if e.triggered_by else None,
                "created_at": e.created_at.isoformat(),
                "log_count": e.logs.count(),
            }
            for e in recent_events
        ]

        # --- Average duration ---
        logs_with_duration = AutomationLog.objects.filter(duration_ms__isnull=False)
        total_logs = logs_with_duration.count()
        if total_logs > 0:
            total_duration = sum(logs_with_duration.values_list("duration_ms", flat=True))
            avg_duration_ms = total_duration / total_logs
        else:
            avg_duration_ms = 0

        return Response({
            "status_distribution": status_distribution,
            "type_distribution": type_distribution,
            "today": {
                "total": today_count,
                "success": today_success,
                "failed": today_failed,
            },
            "daily_trend": daily_trend,
            "recent_events": recent,
            "avg_duration_ms": round(avg_duration_ms, 1),
            "total_events": WorkflowEvent.objects.count(),
            "total_logs": AutomationLog.objects.count(),
        })


class WorkflowTimelineView(APIView):
    """
    GET /api/workflows/dashboard/timeline/

    Returns workflow events grouped by hour for the last 24 hours.
    """
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        description="Workflow events grouped by hour for the last 24 hours.",
        responses={
            200: OpenApiResponse(description="Timeline data retrieved successfully."),
        },
    )
    def get(self, request, *args, **kwargs):
        now = timezone.now()
        day_ago = now - timedelta(hours=24)

        events = WorkflowEvent.objects.filter(created_at__gte=day_ago)

        # Group by hour
        hourly = defaultdict(lambda: {"total": 0, "completed": 0, "failed": 0})
        for event in events:
            hour_key = event.created_at.strftime("%Y-%m-%dT%H:00:00")
            hourly[hour_key]["total"] += 1
            if event.status == WorkflowEvent.Status.COMPLETED:
                hourly[hour_key]["completed"] += 1
            elif event.status in (WorkflowEvent.Status.FAILED, WorkflowEvent.Status.PARTIALLY_COMPLETED):
                hourly[hour_key]["failed"] += 1

        timeline = [
            {
                "hour": hour,
                "total": data["total"],
                "completed": data["completed"],
                "failed": data["failed"],
            }
            for hour, data in sorted(hourly.items())
        ]

        return Response({"timeline": timeline})


class AIInsightsSummaryView(APIView):
    """
    GET /api/workflows/dashboard/ai-insights/

    Returns a summary of recent AI analysis results and trends.
    This endpoint aggregates data from the AI analyzer usage.
    """
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        description="Summary of recent AI analysis results and trends.",
        responses={
            200: OpenApiResponse(description="AI insights retrieved successfully."),
        },
    )
    def get(self, request, *args, **kwargs):
        now = timezone.now()
        week_ago = now - timedelta(days=7)

        # Look at recent workflow events for pattern analysis
        recent_events = WorkflowEvent.objects.filter(created_at__gte=week_ago)

        total = recent_events.count()
        failed = recent_events.filter(
            Q(status=WorkflowEvent.Status.FAILED) |
            Q(status=WorkflowEvent.Status.PARTIALLY_COMPLETED)
        ).count()
        success_rate = round(((total - failed) / total * 100), 1) if total > 0 else 100.0

        # Most common error patterns
        error_logs = AutomationLog.objects.filter(
            success=False,
            created_at__gte=week_ago,
        )
        error_patterns = (
            error_logs
            .values("action")
            .annotate(count=Count("action"))
            .order_by("-count")[:5]
        )

        # Workflow type with most issues
        type_failures = (
            recent_events
            .filter(
                Q(status=WorkflowEvent.Status.FAILED) |
                Q(status=WorkflowEvent.Status.PARTIALLY_COMPLETED)
            )
            .values("workflow_type")
            .annotate(count=Count("workflow_type"))
            .order_by("-count")
        )

        return Response({
            "period": "7d",
            "total_workflows": total,
            "success_rate": success_rate,
            "failed_count": failed,
            "top_error_actions": list(error_patterns),
            "most_failed_types": list(type_failures),
            "recommendations": self._generate_recommendations(
                success_rate, error_patterns, type_failures
            ),
        })

    def _generate_recommendations(self, success_rate, error_patterns, type_failures):
        """Generate human-readable recommendations based on data."""
        recommendations = []

        if success_rate < 80:
            recommendations.append(
                "Workflow success rate is below 80%. Review failing steps and check external service integrations."
            )

        for pattern in error_patterns:
            if pattern["count"] >= 3:
                recommendations.append(
                    f"Action '{pattern['action']}' has failed {pattern['count']} times recently. "
                    f"Consider checking the associated service configuration."
                )

        for tf in type_failures:
            recommendations.append(
                f"Workflow type '{tf['workflow_type']}' has {tf['count']} failures. "
                f"Review the workflow steps for this type."
            )

        if not recommendations:
            recommendations.append("All systems operating normally. No issues detected.")

        return recommendations

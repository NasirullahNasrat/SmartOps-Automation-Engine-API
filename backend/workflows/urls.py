"""
URL configuration for the workflows app.
"""
from django.urls import path
from .views import WorkflowEventListView, WorkflowEventDetailView, AutomationLogListView
from .analytics import DashboardStatsView, WorkflowTimelineView, AIInsightsSummaryView

urlpatterns = [
    path("events/", WorkflowEventListView.as_view(), name="workflow-event-list"),
    path("events/<uuid:event_id>/", WorkflowEventDetailView.as_view(), name="workflow-event-detail"),
    path("logs/", AutomationLogListView.as_view(), name="automation-log-list"),
    # Dashboard analytics
    path("dashboard/stats/", DashboardStatsView.as_view(), name="dashboard-stats"),
    path("dashboard/timeline/", WorkflowTimelineView.as_view(), name="dashboard-timeline"),
    path("dashboard/ai-insights/", AIInsightsSummaryView.as_view(), name="dashboard-ai-insights"),
]

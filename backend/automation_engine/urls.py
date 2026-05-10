"""
URL configuration for the automation_engine app.
"""
from django.urls import path
from .views import (
    AutomationRootView,
    TriggerWorkflowView,
    AnalyzeMessageView,
    EmailSummarizeView,
    N8NWebhookTriggerView,
)

urlpatterns = [
    path("", AutomationRootView.as_view(), name="automation-root"),
    path("trigger/", TriggerWorkflowView.as_view(), name="trigger-workflow"),
    path("analyze/", AnalyzeMessageView.as_view(), name="analyze-message"),
    path("summarize-email/", EmailSummarizeView.as_view(), name="summarize-email"),
    path("trigger-n8n/", N8NWebhookTriggerView.as_view(), name="trigger-n8n"),
]

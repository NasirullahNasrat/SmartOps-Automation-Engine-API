"""
External-facing webhook URLs for n8n integration.

n8n can call these endpoints to trigger actions inside SmartOps.
This is the reverse direction — n8n → SmartOps (as opposed to
SmartOps → n8n which is handled by N8NWebhookTriggerView).

Endpoints:
    POST /api/webhooks/n8n/trigger-workflow/  — n8n triggers a SmartOps workflow
    POST /api/webhooks/n8n/event/             — n8n sends an event to SmartOps
"""
from django.urls import path
from . import n8n_webhook_views

urlpatterns = [
    path("n8n/trigger-workflow/", n8n_webhook_views.N8NIncomingWorkflowView.as_view(), name="n8n-incoming-workflow"),
    path("n8n/event/", n8n_webhook_views.N8NIncomingEventView.as_view(), name="n8n-incoming-event"),
]

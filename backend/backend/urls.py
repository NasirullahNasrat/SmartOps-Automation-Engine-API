"""
Root URL configuration for SmartOps Automation Engine.
"""
from django.contrib import admin
from django.shortcuts import redirect
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

urlpatterns = [
    # Root redirects to API docs
    path("", lambda request: redirect("swagger-ui"), name="root"),
    # Admin
    path("admin/", admin.site.urls),
    # API
    path("api/accounts/", include("accounts.urls")),
    path("api/workflows/", include("workflows.urls")),
    path("api/automation/", include("automation_engine.urls")),
    # n8n webhook endpoint (external-facing for n8n to call)
    path("api/webhooks/", include("automation_engine.n8n_webhook_urls")),
    # OpenAPI docs
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
]

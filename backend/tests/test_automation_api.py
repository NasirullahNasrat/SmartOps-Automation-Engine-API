"""
Tests for the automation engine API — trigger workflow endpoint.
"""
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from unittest.mock import patch

User = get_user_model()

pytestmark = pytest.mark.django_db


class TestTriggerWorkflowAPI:
    """Test the workflow trigger endpoint."""

    @patch("automation_engine.views.run_onboarding_workflow.delay")
    def test_trigger_onboarding_authenticated(self, mock_delay):
        mock_delay.return_value.id = "mock-task-id-123"
        user = User.objects.create_user(
            username="triggeruser",
            email="trigger@example.com",
            password="Pass123!",
        )
        client = APIClient()
        client.force_authenticate(user=user)

        response = client.post(
            "/api/automation/trigger/",
            {
                "workflow_type": "user_onboarding",
                "target_user_id": user.id,
            },
            format="json",
        )
        assert response.status_code == status.HTTP_202_ACCEPTED
        assert response.data["message"] == "Onboarding workflow triggered"
        assert "transaction_id" in response.data
        assert "task_id" in response.data

    @patch("automation_engine.views.run_notification_workflow.delay")
    def test_trigger_notification_authenticated(self, mock_delay):
        mock_delay.return_value.id = "mock-task-id-456"
        user = User.objects.create_user(
            username="notifytrigger",
            email="notify@example.com",
            password="Pass123!",
        )
        client = APIClient()
        client.force_authenticate(user=user)

        response = client.post(
            "/api/automation/trigger/",
            {
                "workflow_type": "notification",
                "target_user_id": user.id,
                "payload": {
                    "email_subject": "Hello",
                    "email_body": "Test body",
                    "sms_message": "Test SMS",
                    "notify_admin": True,
                },
            },
            format="json",
        )
        assert response.status_code == status.HTTP_202_ACCEPTED
        assert response.data["message"] == "Notification workflow triggered"

    def test_trigger_unauthenticated(self):
        client = APIClient()
        response = client.post(
            "/api/automation/trigger/",
            {"workflow_type": "user_onboarding"},
            format="json",
        )
        # SessionAuthentication "succeeds" for anonymous users, so
        # IsAuthenticated raises PermissionDenied (403) instead of
        # NotAuthenticated (401).
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_trigger_invalid_workflow_type(self):
        user = User.objects.create_user(
            username="invaliduser",
            email="invalid@example.com",
            password="Pass123!",
        )
        client = APIClient()
        client.force_authenticate(user=user)

        response = client.post(
            "/api/automation/trigger/",
            {"workflow_type": "invalid_type"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

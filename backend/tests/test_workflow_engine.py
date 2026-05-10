"""
Tests for the workflow engine — core automation logic.
"""
import uuid
import pytest
from django.contrib.auth import get_user_model
from unittest.mock import patch

from workflows.models import WorkflowEvent, AutomationLog
from automation_engine.workflow_engine import WorkflowEngine

User = get_user_model()

pytestmark = pytest.mark.django_db


class TestWorkflowEngine:
    """Test the WorkflowEngine class."""

    @patch("automation_engine.services.EmailService.send_welcome_email")
    @patch("automation_engine.services.SMSService.send_sms")
    @patch("automation_engine.services.AdminNotifier.notify_new_user_registration")
    def test_onboarding_success(
        self,
        mock_notify_admin,
        mock_send_sms,
        mock_send_email,
    ):
        """Test that a full onboarding workflow completes successfully."""
        mock_send_email.return_value = {
            "success": True,
            "message": "Email sent",
            "duration_ms": 100,
        }
        mock_send_sms.return_value = {
            "success": True,
            "message": "SMS sent",
            "duration_ms": 50,
        }
        mock_notify_admin.return_value = {
            "success": True,
            "message": "Admin notified",
            "duration_ms": 30,
        }

        user = User.objects.create_user(
            username="onboarduser",
            email="onboard@example.com",
            password="Pass123!",
            phone_number="+1234567890",
        )

        tx_id = str(uuid.uuid4())
        result = WorkflowEngine.run_onboarding(
            user_id=user.id,
            transaction_id=tx_id,
        )

        assert result["success"] is True

        # Verify the workflow event was created and completed
        event = WorkflowEvent.objects.get(transaction_id=tx_id)
        assert event.status == WorkflowEvent.Status.COMPLETED

        # Verify logs were created for each step
        logs = AutomationLog.objects.filter(workflow_event=event)
        actions = [log.action for log in logs]
        assert "send_email" in actions
        assert "send_sms" in actions
        assert "notify_admin" in actions
        assert "update_record" in actions

        # Verify user was marked as onboarded
        user.refresh_from_db()
        assert user.is_onboarded is True

    @patch("automation_engine.services.EmailService.send_welcome_email")
    def test_onboarding_email_failure(self, mock_send_email):
        """Test that the workflow handles email failure gracefully."""
        mock_send_email.return_value = {
            "success": False,
            "message": "SMTP connection refused",
            "duration_ms": 5000,
        }

        user = User.objects.create_user(
            username="failuser",
            email="fail@example.com",
            password="Pass123!",
            phone_number="+1234567890",
        )

        tx_id = str(uuid.uuid4())
        result = WorkflowEngine.run_onboarding(
            user_id=user.id,
            transaction_id=tx_id,
        )

        # Overall should be False because email failed
        assert result["success"] is False

        event = WorkflowEvent.objects.get(transaction_id=tx_id)
        # Should be partially completed since other steps may succeed
        # (but since we mocked only email, SMS and admin will use real mocks)
        assert event.status in (
            WorkflowEvent.Status.FAILED,
            WorkflowEvent.Status.PARTIALLY_COMPLETED,
        )

    def test_onboarding_user_not_found(self):
        """Test that the workflow handles a missing user."""
        tx_id = str(uuid.uuid4())
        result = WorkflowEngine.run_onboarding(
            user_id=99999,
            transaction_id=tx_id,
        )

        assert result["success"] is False
        assert result["error"] == "User not found"

        event = WorkflowEvent.objects.get(transaction_id=tx_id)
        assert event.status == WorkflowEvent.Status.FAILED

    @patch("automation_engine.services.EmailService.send_notification_email")
    def test_notification_workflow(self, mock_send_email):
        """Test a notification workflow."""
        mock_send_email.return_value = {
            "success": True,
            "message": "Notification sent",
            "duration_ms": 100,
        }

        user = User.objects.create_user(
            username="notifyuser",
            email="notify@example.com",
            password="Pass123!",
        )

        tx_id = str(uuid.uuid4())
        result = WorkflowEngine.run_notification_workflow(
            user_id=user.id,
            transaction_id=tx_id,
            payload={
                "email_subject": "Test Notification",
                "email_body": "This is a test.",
                "notify_admin": False,
            },
        )

        assert result["success"] is True

        event = WorkflowEvent.objects.get(transaction_id=tx_id)
        assert event.status == WorkflowEvent.Status.COMPLETED

    def test_notification_workflow_no_payload(self):
        """Test notification with no actionable payload."""
        user = User.objects.create_user(
            username="nopayload",
            email="nopayload@example.com",
            password="Pass123!",
        )

        tx_id = str(uuid.uuid4())
        result = WorkflowEngine.run_notification_workflow(
            user_id=user.id,
            transaction_id=tx_id,
            payload={},
        )

        assert result["success"] is True
        assert result["message"] == "No steps to execute"

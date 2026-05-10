"""
Tests for the workflows app — models and API views.
"""
import uuid
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

from workflows.models import WorkflowEvent, AutomationLog

User = get_user_model()

pytestmark = pytest.mark.django_db


class TestWorkflowEventModel:
    """Test the WorkflowEvent model."""

    def test_create_workflow_event(self):
        user = User.objects.create_user(
            username="eventuser", email="event@example.com", password="Pass123!"
        )
        event = WorkflowEvent.objects.create(
            workflow_type=WorkflowEvent.WorkflowType.USER_ONBOARDING,
            transaction_id=str(uuid.uuid4()),
            triggered_by=user,
            target_user=user,
            payload={"key": "value"},
        )
        assert event.status == WorkflowEvent.Status.PENDING
        assert event.workflow_type == "user_onboarding"
        assert event.event_id is not None
        assert event.payload == {"key": "value"}

    def test_workflow_event_str(self):
        event = WorkflowEvent.objects.create(
            workflow_type=WorkflowEvent.WorkflowType.NOTIFICATION,
            transaction_id=str(uuid.uuid4()),
        )
        assert "notification" in str(event)
        assert "pending" in str(event)


class TestAutomationLogModel:
    """Test the AutomationLog model."""

    def test_create_automation_log(self):
        event = WorkflowEvent.objects.create(
            workflow_type=WorkflowEvent.WorkflowType.USER_ONBOARDING,
            transaction_id=str(uuid.uuid4()),
        )
        log = AutomationLog.objects.create(
            workflow_event=event,
            action=AutomationLog.Action.SEND_EMAIL,
            message="Welcome email sent",
            success=True,
            duration_ms=150,
        )
        assert log.action == "send_email"
        assert log.log_level == AutomationLog.LogLevel.INFO
        assert log.success is True
        assert log.duration_ms == 150

    def test_automation_log_error(self):
        event = WorkflowEvent.objects.create(
            workflow_type=WorkflowEvent.WorkflowType.USER_ONBOARDING,
            transaction_id=str(uuid.uuid4()),
        )
        log = AutomationLog.objects.create(
            workflow_event=event,
            action=AutomationLog.Action.SEND_SMS,
            log_level=AutomationLog.LogLevel.ERROR,
            message="SMS sending failed: network error",
            success=False,
            duration_ms=5000,
        )
        assert log.success is False
        assert log.log_level == "error"


class TestWorkflowEventAPI:
    """Test the workflow event API endpoints."""

    def test_list_events_authenticated(self):
        user = User.objects.create_user(
            username="listuser", email="list@example.com", password="Pass123!"
        )
        WorkflowEvent.objects.create(
            workflow_type=WorkflowEvent.WorkflowType.USER_ONBOARDING,
            transaction_id=str(uuid.uuid4()),
            target_user=user,
        )
        client = APIClient()
        client.force_authenticate(user=user)
        response = client.get("/api/workflows/events/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] >= 1

    def test_list_events_unauthenticated(self):
        client = APIClient()
        response = client.get("/api/workflows/events/")
        # SessionAuthentication "succeeds" for anonymous users, so
        # IsAuthenticated raises PermissionDenied (403) instead of
        # NotAuthenticated (401).
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_retrieve_event_detail(self):
        user = User.objects.create_user(
            username="detailuser", email="detail@example.com", password="Pass123!"
        )
        event = WorkflowEvent.objects.create(
            workflow_type=WorkflowEvent.WorkflowType.USER_ONBOARDING,
            transaction_id=str(uuid.uuid4()),
            target_user=user,
        )
        client = APIClient()
        client.force_authenticate(user=user)
        response = client.get(f"/api/workflows/events/{event.event_id}/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["workflow_type"] == "user_onboarding"


class TestAutomationLogAPI:
    """Test the automation log API endpoints."""

    def test_list_logs_authenticated(self):
        user = User.objects.create_user(
            username="loguser", email="log@example.com", password="Pass123!"
        )
        event = WorkflowEvent.objects.create(
            workflow_type=WorkflowEvent.WorkflowType.USER_ONBOARDING,
            transaction_id=str(uuid.uuid4()),
        )
        AutomationLog.objects.create(
            workflow_event=event,
            action=AutomationLog.Action.SEND_EMAIL,
            message="Test log entry",
            success=True,
        )
        client = APIClient()
        client.force_authenticate(user=user)
        response = client.get("/api/workflows/logs/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] >= 1

    def test_filter_logs_by_action(self):
        user = User.objects.create_user(
            username="filteruser", email="filter@example.com", password="Pass123!"
        )
        event = WorkflowEvent.objects.create(
            workflow_type=WorkflowEvent.WorkflowType.USER_ONBOARDING,
            transaction_id=str(uuid.uuid4()),
        )
        AutomationLog.objects.create(
            workflow_event=event,
            action=AutomationLog.Action.SEND_EMAIL,
            message="Email log",
            success=True,
        )
        AutomationLog.objects.create(
            workflow_event=event,
            action=AutomationLog.Action.SEND_SMS,
            message="SMS log",
            success=True,
        )
        client = APIClient()
        client.force_authenticate(user=user)
        response = client.get("/api/workflows/logs/?action=send_email")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 1

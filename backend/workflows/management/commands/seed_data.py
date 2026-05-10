"""
Management command to seed the database with sample data for dashboard testing.

Usage:
    python manage.py seed_data
    python manage.py seed_data --clear  # Clear existing data first
"""
import uuid
from datetime import timedelta, datetime
from django.utils import timezone
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from workflows.models import WorkflowEvent, AutomationLog

User = get_user_model()


class Command(BaseCommand):
    help = "Seeds the database with sample workflow events and automation logs"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing workflow events and logs before seeding",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            self.stdout.write("Clearing existing data...")
            AutomationLog.objects.all().delete()
            WorkflowEvent.objects.all().delete()
            self.stdout.write(self.style.SUCCESS("Cleared all events and logs."))

        # Ensure we have a test user
        user, created = User.objects.get_or_create(
            username="demo_user",
            defaults={
                "email": "demo@example.com",
                "is_active": True,
            },
        )
        if created:
            user.set_password("demo1234")
            user.save()
            self.stdout.write(f"Created demo user: {user.username}")

        now = timezone.now()

        # ── Workflow Events ──
        events_data = [
            {
                "workflow_type": "onboarding",
                "status": WorkflowEvent.Status.COMPLETED,
                "transaction_id": str(uuid.uuid4()),
                "triggered_by": user,
                "target_user": user,
                "started_at": now - timedelta(hours=48, minutes=30),
                "completed_at": now - timedelta(hours=48, minutes=25),
                "created_at": now - timedelta(hours=48, minutes=31),
            },
            {
                "workflow_type": "onboarding",
                "status": WorkflowEvent.Status.COMPLETED,
                "transaction_id": str(uuid.uuid4()),
                "triggered_by": user,
                "target_user": user,
                "started_at": now - timedelta(hours=36),
                "completed_at": now - timedelta(hours=35, minutes=55),
                "created_at": now - timedelta(hours=36, minutes=1),
            },
            {
                "workflow_type": "notification",
                "status": WorkflowEvent.Status.COMPLETED,
                "transaction_id": str(uuid.uuid4()),
                "triggered_by": user,
                "started_at": now - timedelta(hours=24),
                "completed_at": now - timedelta(hours=23, minutes=58),
                "created_at": now - timedelta(hours=24, minutes=1),
            },
            {
                "workflow_type": "notification",
                "status": WorkflowEvent.Status.FAILED,
                "transaction_id": str(uuid.uuid4()),
                "triggered_by": user,
                "error_message": "SMTP connection timeout after 30 seconds",
                "started_at": now - timedelta(hours=12),
                "completed_at": now - timedelta(hours=11, minutes=59),
                "created_at": now - timedelta(hours=12, minutes=1),
            },
            {
                "workflow_type": "onboarding",
                "status": WorkflowEvent.Status.RUNNING,
                "transaction_id": str(uuid.uuid4()),
                "triggered_by": user,
                "target_user": user,
                "started_at": now - timedelta(minutes=5),
                "created_at": now - timedelta(minutes=6),
            },
            {
                "workflow_type": "notification",
                "status": WorkflowEvent.Status.PENDING,
                "transaction_id": str(uuid.uuid4()),
                "triggered_by": user,
                "created_at": now - timedelta(minutes=2),
            },
            {
                "workflow_type": "onboarding",
                "status": WorkflowEvent.Status.PARTIALLY_COMPLETED,
                "transaction_id": str(uuid.uuid4()),
                "triggered_by": user,
                "target_user": user,
                "error_message": "SMS delivery failed after 3 retries",
                "started_at": now - timedelta(hours=6),
                "completed_at": now - timedelta(hours=5, minutes=58),
                "created_at": now - timedelta(hours=6, minutes=1),
            },
            {
                "workflow_type": "notification",
                "status": WorkflowEvent.Status.COMPLETED,
                "transaction_id": str(uuid.uuid4()),
                "triggered_by": user,
                "started_at": now - timedelta(hours=3),
                "completed_at": now - timedelta(hours=2, minutes=57),
                "created_at": now - timedelta(hours=3, minutes=1),
            },
            {
                "workflow_type": "onboarding",
                "status": WorkflowEvent.Status.COMPLETED,
                "transaction_id": str(uuid.uuid4()),
                "triggered_by": user,
                "target_user": user,
                "started_at": now - timedelta(hours=1),
                "completed_at": now - timedelta(minutes=58),
                "created_at": now - timedelta(hours=1, minutes=1),
            },
            {
                "workflow_type": "notification",
                "status": WorkflowEvent.Status.FAILED,
                "transaction_id": str(uuid.uuid4()),
                "triggered_by": user,
                "error_message": "Rate limit exceeded: 100 requests per minute",
                "started_at": now - timedelta(minutes=30),
                "completed_at": now - timedelta(minutes=29),
                "created_at": now - timedelta(minutes=31),
            },
        ]

        created_events = []
        for data in events_data:
            event = WorkflowEvent.objects.create(**data)
            created_events.append(event)
            self.stdout.write(
                f"  Created event: {event.workflow_type} [{event.status}] "
                f"tx={event.transaction_id[:8]}..."
            )

        # ── Automation Logs ──
        logs_data = [
            # Event 1: onboarding - completed
            {
                "workflow_event": created_events[0],
                "action": AutomationLog.Action.SAVE_DATA,
                "log_level": AutomationLog.LogLevel.INFO,
                "message": "User data saved successfully",
                "success": True,
                "duration_ms": 120,
                "created_at": now - timedelta(hours=48, minutes=30),
            },
            {
                "workflow_event": created_events[0],
                "action": AutomationLog.Action.SEND_EMAIL,
                "log_level": AutomationLog.LogLevel.INFO,
                "message": "Welcome email sent to demo@example.com",
                "success": True,
                "duration_ms": 3450,
                "created_at": now - timedelta(hours=48, minutes=29),
            },
            {
                "workflow_event": created_events[0],
                "action": AutomationLog.Action.SEND_SMS,
                "log_level": AutomationLog.LogLevel.INFO,
                "message": "SMS notification sent to +1-555-0100",
                "success": True,
                "duration_ms": 890,
                "created_at": now - timedelta(hours=48, minutes=28),
            },
            {
                "workflow_event": created_events[0],
                "action": AutomationLog.Action.NOTIFY_ADMIN,
                "log_level": AutomationLog.LogLevel.INFO,
                "message": "Admin notified of new user registration",
                "success": True,
                "duration_ms": 210,
                "created_at": now - timedelta(hours=48, minutes=27),
            },
            {
                "workflow_event": created_events[0],
                "action": AutomationLog.Action.UPDATE_RECORD,
                "log_level": AutomationLog.LogLevel.INFO,
                "message": "User profile updated: onboarding status set to completed",
                "success": True,
                "duration_ms": 50,
                "created_at": now - timedelta(hours=48, minutes=25),
            },
            # Event 4: notification - failed
            {
                "workflow_event": created_events[3],
                "action": AutomationLog.Action.SEND_EMAIL,
                "log_level": AutomationLog.LogLevel.ERROR,
                "message": "SMTP connection timeout after 30 seconds",
                "success": False,
                "duration_ms": 30000,
                "created_at": now - timedelta(hours=12),
            },
            {
                "workflow_event": created_events[3],
                "action": AutomationLog.Action.SEND_EMAIL,
                "log_level": AutomationLog.LogLevel.ERROR,
                "message": "Retry 1: SMTP connection timeout",
                "success": False,
                "duration_ms": 30000,
                "created_at": now - timedelta(hours=11, minutes=59, seconds=30),
            },
            {
                "workflow_event": created_events[3],
                "action": AutomationLog.Action.SEND_EMAIL,
                "log_level": AutomationLog.LogLevel.ERROR,
                "message": "Retry 2: SMTP connection timeout - giving up",
                "success": False,
                "duration_ms": 30000,
                "created_at": now - timedelta(hours=11, minutes=59),
            },
            # Event 7: onboarding - partially completed
            {
                "workflow_event": created_events[6],
                "action": AutomationLog.Action.SAVE_DATA,
                "log_level": AutomationLog.LogLevel.INFO,
                "message": "User data saved successfully",
                "success": True,
                "duration_ms": 95,
                "created_at": now - timedelta(hours=6),
            },
            {
                "workflow_event": created_events[6],
                "action": AutomationLog.Action.SEND_EMAIL,
                "log_level": AutomationLog.LogLevel.INFO,
                "message": "Welcome email sent successfully",
                "success": True,
                "duration_ms": 2100,
                "created_at": now - timedelta(hours=5, minutes=59),
            },
            {
                "workflow_event": created_events[6],
                "action": AutomationLog.Action.SEND_SMS,
                "log_level": AutomationLog.LogLevel.ERROR,
                "message": "SMS delivery failed after 3 retries: carrier rejected",
                "success": False,
                "duration_ms": 15000,
                "created_at": now - timedelta(hours=5, minutes=58),
            },
            # Event 10: notification - failed (rate limit)
            {
                "workflow_event": created_events[9],
                "action": AutomationLog.Action.SEND_EMAIL,
                "log_level": AutomationLog.LogLevel.ERROR,
                "message": "Rate limit exceeded: 100 requests per minute",
                "success": False,
                "duration_ms": 500,
                "created_at": now - timedelta(minutes=30),
            },
            # Standalone logs — attach to the last event since workflow_event is required
            {
                "workflow_event": created_events[-1],
                "action": AutomationLog.Action.EXTERNAL_API_CALL,
                "log_level": AutomationLog.LogLevel.WARNING,
                "message": "n8n webhook delivery delayed by 2.3s",
                "success": True,
                "duration_ms": 2300,
                "created_at": now - timedelta(minutes=15),
            },
            {
                "workflow_event": created_events[-1],
                "action": AutomationLog.Action.EXTERNAL_API_CALL,
                "log_level": AutomationLog.LogLevel.INFO,
                "message": "Jira ticket SMART-42 created successfully",
                "success": True,
                "duration_ms": 1800,
                "created_at": now - timedelta(minutes=10),
            },
            {
                "workflow_event": created_events[-1],
                "action": AutomationLog.Action.NOTIFY_ADMIN,
                "log_level": AutomationLog.LogLevel.INFO,
                "message": "Weekly automation summary report sent",
                "success": True,
                "duration_ms": 4200,
                "created_at": now - timedelta(minutes=5),
            },
        ]

        for data in logs_data:
            log = AutomationLog.objects.create(**data)
            self.stdout.write(
                f"  Created log: {log.action} [{log.log_level}] "
                f"{'[OK]' if log.success else '[FAIL]'} ({log.duration_ms}ms)"
            )

        self.stdout.write(self.style.SUCCESS(
            f"\nSeeded {len(created_events)} workflow events and {len(logs_data)} automation logs."
        ))

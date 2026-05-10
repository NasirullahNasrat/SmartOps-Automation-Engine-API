"""
External service integrations for the automation engine.

Provides mock implementations for:
    - EmailService: Send emails (console-based mock)
    - SMSService: Send SMS messages (console-based mock)
    - AdminNotifier: Notify administrators

In production, replace the mock implementations with real API calls
(e.g., SendGrid, Twilio, Slack webhooks).
"""
import logging
import time
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


class EmailService:
    """
    Handles sending emails.

    In development, emails are printed to the console.
    In production, configure a real SMTP backend in settings.
    """

    @staticmethod
    def send_welcome_email(user_email: str, username: str) -> dict:
        """
        Send a welcome email to a newly registered user.

        Returns:
            dict with keys: success, message, duration_ms
        """
        start = time.time()
        result = {"success": False, "message": "", "duration_ms": 0}

        try:
            subject = f"Welcome to SmartOps, {username}!"
            message = (
                f"Hi {username},\n\n"
                f"Welcome to SmartOps Automation Engine!\n\n"
                f"Your account has been created successfully. "
                f"You can now log in and start using the platform.\n\n"
                f"Best regards,\nThe SmartOps Team"
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user_email],
                fail_silently=False,
            )

            elapsed = int((time.time() - start) * 1000)
            result.update({
                "success": True,
                "message": f"Welcome email sent to {user_email}",
                "duration_ms": elapsed,
            })
            logger.info("Email sent to %s (%d ms)", user_email, elapsed)

        except Exception as exc:
            elapsed = int((time.time() - start) * 1000)
            result.update({
                "success": False,
                "message": f"Failed to send email to {user_email}: {exc}",
                "duration_ms": elapsed,
            })
            logger.error("Email failed for %s: %s", user_email, exc)

        return result

    @staticmethod
    def send_notification_email(
        recipient_email: str, subject: str, body: str
    ) -> dict:
        """Send a generic notification email."""
        start = time.time()
        result = {"success": False, "message": "", "duration_ms": 0}

        try:
            send_mail(
                subject=subject,
                message=body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient_email],
                fail_silently=False,
            )
            elapsed = int((time.time() - start) * 1000)
            result.update({
                "success": True,
                "message": f"Notification email sent to {recipient_email}",
                "duration_ms": elapsed,
            })
        except Exception as exc:
            elapsed = int((time.time() - start) * 1000)
            result.update({
                "success": False,
                "message": f"Notification email failed: {exc}",
                "duration_ms": elapsed,
            })

        return result


class SMSService:
    """
    Handles sending SMS messages.

    Mock implementation — logs to console.
    Replace with Twilio or similar in production.
    """

    @staticmethod
    def send_sms(phone_number: str, message: str) -> dict:
        """
        Send an SMS message.

        Returns:
            dict with keys: success, message, duration_ms
        """
        start = time.time()
        result = {"success": False, "message": "", "duration_ms": 0}

        try:
            # Simulate API call delay
            time.sleep(0.1)

            # Mock SMS sending — log it
            logger.info(
                "[SMS MOCK] To: %s | Body: %s",
                phone_number,
                message,
            )

            elapsed = int((time.time() - start) * 1000)
            result.update({
                "success": True,
                "message": f"SMS sent to {phone_number}",
                "duration_ms": elapsed,
            })

        except Exception as exc:
            elapsed = int((time.time() - start) * 1000)
            result.update({
                "success": False,
                "message": f"SMS failed for {phone_number}: {exc}",
                "duration_ms": elapsed,
            })

        return result


class AdminNotifier:
    """
    Notifies system administrators about important events.

    Mock implementation — logs to console.
    Replace with Slack webhook, PagerDuty, or email in production.
    """

    ADMIN_EMAIL = "admin@smartops.local"

    @staticmethod
    def notify_new_user_registration(user_info: dict) -> dict:
        """
        Notify admins that a new user has registered.

        Returns:
            dict with keys: success, message, duration_ms
        """
        start = time.time()
        result = {"success": False, "message": "", "duration_ms": 0}

        try:
            subject = "New User Registration"
            body = (
                f"A new user has registered:\n\n"
                f"  Username: {user_info.get('username')}\n"
                f"  Email: {user_info.get('email')}\n"
                f"  Name: {user_info.get('full_name', 'N/A')}\n"
                f"  Company: {user_info.get('company', 'N/A')}\n"
                f"  Role: {user_info.get('role', 'N/A')}\n"
            )

            # Send email to admin
            email_result = EmailService.send_notification_email(
                recipient_email=AdminNotifier.ADMIN_EMAIL,
                subject=subject,
                body=body,
            )

            # Also log to console as a mock Slack/webhook notification
            logger.info("[ADMIN NOTIFY] %s", subject)
            logger.info("[ADMIN NOTIFY] %s", body)

            elapsed = int((time.time() - start) * 1000)
            result.update({
                "success": email_result["success"],
                "message": f"Admin notified about new user: {user_info.get('username')}",
                "duration_ms": elapsed,
            })

        except Exception as exc:
            elapsed = int((time.time() - start) * 1000)
            result.update({
                "success": False,
                "message": f"Admin notification failed: {exc}",
                "duration_ms": elapsed,
            })

        return result

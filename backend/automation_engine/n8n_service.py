"""
n8n Integration Service — triggers external n8n workflows from SmartOps.

Provides:
    - N8NWebhookClient: Send payloads to n8n webhook URLs
    - N8NWorkflowTrigger: Trigger n8n workflows and handle responses

n8n (https://n8n.io) is a workflow automation tool. This service
lets SmartOps send events to n8n so that n8n can orchestrate
external actions (Slack, Jira, Google Sheets, etc.) and optionally
send results back.
"""
import json
import logging
import time
from typing import Optional
from urllib.parse import urljoin

from django.conf import settings

logger = logging.getLogger(__name__)


class N8NWebhookClient:
    """
    Sends events to n8n webhook URLs.

    Configuration (from Django settings):
        N8N_BASE_URL       — base URL of the n8n instance (e.g. http://localhost:5678)
        N8N_API_KEY        — optional API key for authenticated webhooks
        N8N_WEBHOOK_PATH   — default path appended to base URL (e.g. /webhook/smartops)
        N8N_TIMEOUT        — request timeout in seconds (default: 30)
    """

    def __init__(self):
        self.base_url = getattr(settings, "N8N_BASE_URL", "http://localhost:5678").rstrip("/")
        self.api_key = getattr(settings, "N8N_API_KEY", "")
        self.webhook_path = getattr(settings, "N8N_WEBHOOK_PATH", "/webhook/smartops")
        self.timeout = getattr(settings, "N8N_TIMEOUT", 30)

    def trigger_workflow(
        self,
        event_type: str,
        payload: dict,
        webhook_path: Optional[str] = None,
    ) -> dict:
        """
        Send an event to an n8n webhook.

        Args:
            event_type: A label for the event (e.g. "new_user", "notification").
            payload:    The data to send to n8n.
            webhook_path: Override the default webhook path.

        Returns:
            dict with keys:
                - success: bool
                - status_code: int
                - response: dict (parsed JSON from n8n) or str
                - duration_ms: int
        """
        url = urljoin(self.base_url, webhook_path or self.webhook_path)
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "SmartOps-Automation-Engine/1.0",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        body = {
            "event": event_type,
            "source": "smartops_automation_engine",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "payload": payload,
        }

        logger.info(
            "Sending event '%s' to n8n webhook: %s (%d bytes)",
            event_type,
            url,
            len(json.dumps(body)),
        )

        start = time.time()
        try:
            import requests
            resp = requests.post(
                url,
                json=body,
                headers=headers,
                timeout=self.timeout,
            )
            elapsed = int((time.time() - start) * 1000)
            resp.raise_for_status()

            try:
                response_data = resp.json()
            except (json.JSONDecodeError, ValueError):
                response_data = resp.text

            logger.info(
                "n8n webhook responded in %d ms with status %d",
                elapsed,
                resp.status_code,
            )
            return {
                "success": True,
                "status_code": resp.status_code,
                "response": response_data,
                "duration_ms": elapsed,
            }

        except ImportError:
            logger.error("requests package is not installed. Run: pip install requests")
            return {
                "success": False,
                "status_code": 0,
                "response": "requests package not installed",
                "duration_ms": int((time.time() - start) * 1000),
            }
        except requests.RequestException as exc:
            elapsed = int((time.time() - start) * 1000)
            logger.error("n8n webhook request failed: %s", exc)
            return {
                "success": False,
                "status_code": getattr(exc.response, "status_code", 0) if hasattr(exc, "response") else 0,
                "response": str(exc),
                "duration_ms": elapsed,
            }


class N8NWorkflowTrigger:
    """
    Higher-level interface for triggering specific n8n workflows.

    Each method corresponds to a common automation scenario.
    """

    def __init__(self, client: Optional[N8NWebhookClient] = None):
        self.client = client or N8NWebhookClient()

    def trigger_onboarding_webhook(self, user_data: dict) -> dict:
        """
        Notify n8n about a new user registration so it can perform
        external actions (e.g., create Slack account, add to Mailchimp,
        create Jira ticket).
        """
        return self.client.trigger_workflow(
            event_type="user_onboarding",
            payload=user_data,
        )

    def trigger_notification_webhook(self, notification_data: dict) -> dict:
        """
        Send a notification event to n8n for external delivery
        (e.g., Slack message, Teams notification, PagerDuty alert).
        """
        return self.client.trigger_workflow(
            event_type="notification",
            payload=notification_data,
        )

    def trigger_custom_webhook(self, event_type: str, payload: dict) -> dict:
        """
        Send a custom event to n8n.
        """
        return self.client.trigger_workflow(
            event_type=event_type,
            payload=payload,
        )

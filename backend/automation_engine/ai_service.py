"""
AI Service — LLM-powered analysis for the SmartOps Automation Engine.

Provides:
    - WorkflowAnalyzer: Sentiment/urgency/category analysis of messages
    - EmailSummarizer: Summarize emails, extract tasks, store results

Uses OpenAI-compatible API (works with OpenAI, Azure OpenAI, Ollama,
or any provider offering a compatible endpoint).
"""
import json
import logging
import time
from dataclasses import dataclass, field, asdict
from typing import Optional

from django.conf import settings

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class AnalysisResult:
    """Result of analyzing a message."""
    sentiment: str = "neutral"
    urgency: str = "low"
    suggested_response: str = ""
    category: str = "general"
    confidence: float = 0.0
    raw_response: str = ""


@dataclass
class EmailSummaryResult:
    """Result of summarizing an email."""
    subject: str = ""
    summary: str = ""
    extracted_tasks: list = field(default_factory=list)
    key_points: list = field(default_factory=list)
    priority: str = "normal"
    suggested_labels: list = field(default_factory=list)
    raw_response: str = ""


# ---------------------------------------------------------------------------
# AI Client
# ---------------------------------------------------------------------------

class AIClient:
    """
    Thin wrapper around an OpenAI-compatible chat completion API.

    Reads configuration from Django settings:
        AI_API_KEY       — API key (default: empty, uses openai env var)
        AI_MODEL         — model name (default: gpt-4o-mini)
        AI_API_BASE      — base URL (default: https://api.openai.com/v1)
        AI_MAX_TOKENS    — max tokens per response (default: 1024)
        AI_TEMPERATURE   — temperature (default: 0.3)
    """

    def __init__(self):
        self.api_key = getattr(settings, "AI_API_KEY", "")
        self.model = getattr(settings, "AI_MODEL", "gpt-4o-mini")
        self.api_base = getattr(settings, "AI_API_BASE", "https://api.openai.com/v1")
        self.max_tokens = getattr(settings, "AI_MAX_TOKENS", 1024)
        self.temperature = getattr(settings, "AI_TEMPERATURE", 0.3)
        self._client = None

    @property
    def client(self):
        """Lazy-init the OpenAI client."""
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(
                    api_key=self.api_key,
                    base_url=self.api_base,
                )
            except ImportError:
                logger.error(
                    "openai package is not installed. "
                    "Run: pip install openai"
                )
                raise
        return self._client

    def chat(self, system_prompt: str, user_prompt: str) -> str:
        """
        Send a chat completion request and return the response text.

        Args:
            system_prompt: System-level instructions for the AI.
            user_prompt:  The user message / content to analyze.

        Returns:
            The model's response text.

        Raises:
            RuntimeError: If the API call fails after retries.
        """
        max_retries = 2
        last_error = None

        for attempt in range(1, max_retries + 2):
            try:
                start = time.time()
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                )
                elapsed = int((time.time() - start) * 1000)
                content = response.choices[0].message.content.strip()
                logger.info(
                    "AI chat completed in %d ms (model=%s, tokens=%d)",
                    elapsed,
                    self.model,
                    response.usage.total_tokens if response.usage else 0,
                )
                return content

            except Exception as exc:
                last_error = exc
                logger.warning(
                    "AI chat attempt %d failed: %s",
                    attempt,
                    exc,
                )
                if attempt <= max_retries:
                    time.sleep(1 * attempt)

        raise RuntimeError(f"AI chat failed after {max_retries + 1} attempts: {last_error}")


# ---------------------------------------------------------------------------
# Workflow Analyzer
# ---------------------------------------------------------------------------

class WorkflowAnalyzer:
    """
    Analyzes a user message and returns:
        - sentiment (positive / negative / neutral / frustrated)
        - urgency (low / medium / high / critical)
        - suggested response
        - category (e.g., order_issue, billing, support, general)
    """

    SYSTEM_PROMPT = """You are an AI workflow analyzer for a business automation system.
Analyze the given message and return a JSON object with exactly these fields:
{
  "sentiment": "positive|negative|neutral|frustrated",
  "urgency": "low|medium|high|critical",
  "suggested_response": "A brief suggested reply or action to take",
  "category": "order_issue|billing|support|feedback|general|urgent_escalation"
}
Return ONLY valid JSON, no markdown, no explanation."""

    def __init__(self, client: Optional[AIClient] = None):
        self.client = client or AIClient()

    def analyze(self, message: str) -> AnalysisResult:
        """
        Analyze a message and return structured insights.

        Args:
            message: The raw message text to analyze.

        Returns:
            AnalysisResult with sentiment, urgency, suggested_response, category.
        """
        logger.info("Analyzing message (%d chars)", len(message))

        try:
            raw = self.client.chat(self.SYSTEM_PROMPT, message)
            data = json.loads(raw)
            result = AnalysisResult(
                sentiment=data.get("sentiment", "neutral"),
                urgency=data.get("urgency", "low"),
                suggested_response=data.get("suggested_response", ""),
                category=data.get("category", "general"),
                confidence=0.85,
                raw_response=raw,
            )
        except (json.JSONDecodeError, RuntimeError) as exc:
            logger.error("Analysis failed: %s", exc)
            result = AnalysisResult(
                sentiment="neutral",
                urgency="low",
                suggested_response="Unable to analyze at this time.",
                category="general",
                confidence=0.0,
                raw_response=str(exc),
            )

        logger.info(
            "Analysis result: sentiment=%s, urgency=%s, category=%s",
            result.sentiment,
            result.urgency,
            result.category,
        )
        return result


# ---------------------------------------------------------------------------
# Email Summarizer
# ---------------------------------------------------------------------------

class EmailSummarizer:
    """
    Ingests an email, uses AI to:
        1. Summarize the content
        2. Extract actionable tasks
        3. Identify key points
        4. Assign priority and labels

    The result can be stored as a WorkflowEvent and trigger notifications.
    """

    SYSTEM_PROMPT = """You are an AI email summarizer for a business automation system.
Analyze the given email content and return a JSON object with exactly these fields:
{
  "subject": "A concise subject line for this email",
  "summary": "A 2-3 sentence summary of the email content",
  "extracted_tasks": ["Task 1", "Task 2", ...],
  "key_points": ["Point 1", "Point 2", ...],
  "priority": "low|normal|high|critical",
  "suggested_labels": ["label1", "label2", ...]
}
Return ONLY valid JSON, no markdown, no explanation."""

    def __init__(self, client: Optional[AIClient] = None):
        self.client = client or AIClient()

    def summarize(self, email_content: str, email_subject: str = "") -> EmailSummaryResult:
        """
        Summarize an email and extract tasks.

        Args:
            email_content: The body of the email.
            email_subject: Optional subject line for context.

        Returns:
            EmailSummaryResult with summary, tasks, key points, priority, labels.
        """
        logger.info(
            "Summarizing email (subject=%s, body=%d chars)",
            email_subject or "(no subject)",
            len(email_content),
        )

        user_prompt = f"Subject: {email_subject}\n\nBody:\n{email_content}" if email_subject else email_content

        try:
            raw = self.client.chat(self.SYSTEM_PROMPT, user_prompt)
            data = json.loads(raw)
            result = EmailSummaryResult(
                subject=data.get("subject", email_subject),
                summary=data.get("summary", ""),
                extracted_tasks=data.get("extracted_tasks", []),
                key_points=data.get("key_points", []),
                priority=data.get("priority", "normal"),
                suggested_labels=data.get("suggested_labels", []),
                raw_response=raw,
            )
        except (json.JSONDecodeError, RuntimeError) as exc:
            logger.error("Email summarization failed: %s", exc)
            result = EmailSummaryResult(
                subject=email_subject,
                summary="Failed to summarize email.",
                priority="normal",
                raw_response=str(exc),
            )

        logger.info(
            "Email summary: %d tasks, %d key points, priority=%s",
            len(result.extracted_tasks),
            len(result.key_points),
            result.priority,
        )
        return result

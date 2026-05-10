"""
App configuration for the automation_engine app.
"""
from django.apps import AppConfig


class AutomationEngineConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "automation_engine"
    verbose_name = "Automation Engine"

"""
Custom User model for SmartOps Automation Engine.

Extends Django's AbstractUser with additional fields relevant
to the automation workflow system.
"""
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Custom user model with additional profile fields.

    Fields beyond AbstractUser:
        - user_id: UUID primary key for external references
        - phone_number: For SMS notifications
        - company: Company/organization name
        - role: User role in the system
        - is_onboarded: Whether the onboarding workflow has completed
        - email_verified: Whether the user's email has been verified
        - phone_verified: Whether the user's phone has been verified
        - metadata: Flexible JSON store for extra attributes
    """

    class Role(models.TextChoices):
        ADMIN = "admin", _("Admin")
        MANAGER = "manager", _("Manager")
        OPERATOR = "operator", _("Operator")
        VIEWER = "viewer", _("Viewer")

    user_id = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
        db_index=True,
        verbose_name=_("Public User ID"),
        help_text=_("UUID exposed via API (not the internal PK)."),
    )
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        default="",
        verbose_name=_("Phone Number"),
    )
    company = models.CharField(
        max_length=255,
        blank=True,
        default="",
        verbose_name=_("Company"),
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.OPERATOR,
        verbose_name=_("Role"),
    )
    is_onboarded = models.BooleanField(
        default=False,
        verbose_name=_("Onboarding Complete"),
        help_text=_("Set to True once the onboarding workflow finishes."),
    )
    email_verified = models.BooleanField(
        default=False,
        verbose_name=_("Email Verified"),
    )
    phone_verified = models.BooleanField(
        default=False,
        verbose_name=_("Phone Verified"),
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Metadata"),
        help_text=_("Arbitrary JSON data for extensibility."),
    )

    # Fix related_name clashes with auth.User
    groups = models.ManyToManyField(
        "auth.Group",
        verbose_name=_("groups"),
        blank=True,
        help_text=_(
            "The groups this user belongs to. A user will get all permissions "
            "granted to each of their groups."
        ),
        related_name="custom_user_set",
        related_query_name="user",
    )
    user_permissions = models.ManyToManyField(
        "auth.Permission",
        verbose_name=_("user permissions"),
        blank=True,
        help_text=_("Specific permissions for this user."),
        related_name="custom_user_set",
        related_query_name="user",
    )

    class Meta:
        verbose_name = _("User")
        verbose_name_plural = _("Users")
        ordering = ["-date_joined"]

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.email})"

    def get_profile(self):
        """Return a dict of profile information."""
        return {
            "user_id": str(self.user_id),
            "username": self.username,
            "email": self.email,
            "full_name": self.get_full_name(),
            "phone_number": self.phone_number,
            "company": self.company,
            "role": self.role,
            "is_onboarded": self.is_onboarded,
            "email_verified": self.email_verified,
            "phone_verified": self.phone_verified,
            "date_joined": self.date_joined.isoformat(),
        }

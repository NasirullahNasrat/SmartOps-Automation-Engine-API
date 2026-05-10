"""
Admin configuration for the accounts app.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = [
        "username",
        "email",
        "role",
        "is_onboarded",
        "email_verified",
        "phone_verified",
        "is_active",
    ]
    list_filter = ["role", "is_onboarded", "email_verified", "is_active"]
    search_fields = ["username", "email", "company"]
    ordering = ["-date_joined"]

    fieldsets = (
        (None, {"fields": ("username", "password")}),
        (
            _("Personal info"),
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                    "phone_number",
                    "company",
                )
            },
        ),
        (
            _("Permissions"),
            {
                "fields": (
                    "role",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (
            _("Workflow Status"),
            {
                "fields": (
                    "is_onboarded",
                    "email_verified",
                    "phone_verified",
                ),
            },
        ),
        (
            _("Important dates"),
            {"fields": ("last_login", "date_joined")},
        ),
        (
            _("Metadata"),
            {"fields": ("user_id", "metadata"), "classes": ("collapse",)},
        ),
    )
    readonly_fields = ["user_id", "date_joined", "last_login"]

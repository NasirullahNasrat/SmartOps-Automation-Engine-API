"""
Tests for the accounts app — models, serializers, and API views.
"""
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()

pytestmark = pytest.mark.django_db


class TestUserModel:
    """Test the custom User model."""

    def test_create_user(self):
        user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="SecurePass123!",
            phone_number="+1234567890",
            company="Test Corp",
        )
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.phone_number == "+1234567890"
        assert user.company == "Test Corp"
        assert user.role == User.Role.OPERATOR
        assert user.is_onboarded is False
        assert user.email_verified is False
        assert user.user_id is not None
        assert str(user.user_id) != ""

    def test_user_str(self):
        user = User.objects.create_user(
            username="johndoe",
            email="john@example.com",
            password="SecurePass123!",
            first_name="John",
            last_name="Doe",
        )
        assert str(user) == "John Doe (john@example.com)"

    def test_get_profile(self):
        user = User.objects.create_user(
            username="janedoe",
            email="jane@example.com",
            password="SecurePass123!",
        )
        profile = user.get_profile()
        assert profile["username"] == "janedoe"
        assert profile["email"] == "jane@example.com"
        assert "user_id" in profile
        assert "date_joined" in profile


class TestUserRegistrationAPI:
    """Test the user registration endpoint."""

    def test_register_user_success(self):
        client = APIClient()
        data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "StrongPass123!",
            "password_confirm": "StrongPass123!",
            "first_name": "New",
            "last_name": "User",
            "phone_number": "+9876543210",
            "company": "New Corp",
        }
        response = client.post("/api/accounts/register/", data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["message"] == "User registered successfully. Onboarding workflow initiated."
        assert response.data["user"]["username"] == "newuser"
        assert response.data["user"]["email"] == "newuser@example.com"

    def test_register_user_password_mismatch(self):
        client = APIClient()
        data = {
            "username": "badpass",
            "email": "bad@example.com",
            "password": "StrongPass123!",
            "password_confirm": "DifferentPass456!",
        }
        response = client.post("/api/accounts/register/", data, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Passwords do not match" in str(response.data)

    def test_register_user_duplicate_username(self):
        User.objects.create_user(username="dupuser", email="dup@example.com", password="Pass123!")
        client = APIClient()
        data = {
            "username": "dupuser",
            "email": "dup2@example.com",
            "password": "StrongPass123!",
            "password_confirm": "StrongPass123!",
        }
        response = client.post("/api/accounts/register/", data, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST


class TestUserProfileAPI:
    """Test the user profile endpoint."""

    def test_get_profile_authenticated(self):
        user = User.objects.create_user(
            username="profileuser",
            email="profile@example.com",
            password="SecurePass123!",
        )
        client = APIClient()
        client.force_authenticate(user=user)
        response = client.get("/api/accounts/profile/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["username"] == "profileuser"
        assert response.data["email"] == "profile@example.com"

    def test_get_profile_unauthenticated(self):
        client = APIClient()
        response = client.get("/api/accounts/profile/")
        # SessionAuthentication "succeeds" for anonymous users, so
        # IsAuthenticated raises PermissionDenied (403) instead of
        # NotAuthenticated (401).
        assert response.status_code == status.HTTP_403_FORBIDDEN

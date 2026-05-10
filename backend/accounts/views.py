"""
Views for the accounts app.

Provides:
    - UserRegistrationView: Register a new user (no auth required)
    - UserProfileView: Retrieve the authenticated user's profile
"""
from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from .serializers import UserRegistrationSerializer, UserProfileSerializer

User = get_user_model()


class UserRegistrationView(generics.CreateAPIView):
    """
    POST /api/accounts/register/

    Register a new user. No authentication required.
    On success, triggers the onboarding workflow automatically
    (via a signal or Celery task).
    """
    queryset = User.objects.all()
    permission_classes = [permissions.AllowAny]
    serializer_class = UserRegistrationSerializer
    throttle_classes = [AnonRateThrottle]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # The onboarding workflow is triggered by the
        # `post_save` signal in accounts/signals.py
        return Response(
            {
                "message": "User registered successfully. Onboarding workflow initiated.",
                "user": UserProfileSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class UserProfileView(generics.RetrieveAPIView):
    """
    GET /api/accounts/profile/

    Retrieve the authenticated user's profile.
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

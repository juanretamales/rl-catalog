import json
from django.urls import reverse
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

User = get_user_model()

class APITestMixin:
    """Mixin providing common setup and helper methods for API tests."""

    client = APIClient()

    @classmethod
    def setUpTestData(cls):
        # Create users with different roles
        cls.user = User.objects.create_user(username='user', password='pass')
        cls.staff = User.objects.create_user(username='staff', password='pass', is_staff=True)
        cls.admin = User.objects.create_superuser(username='admin', password='pass')

    def auth_client(self, user):
        self.client.force_authenticate(user=user)
        return self.client

    def get_endpoint(self, name, pk=None):
        """Resolve URL for a viewset by its router name.
        ``name`` is the basename used in router registration.
        If ``pk`` is provided, the detail URL is returned.
        """
        if pk is None:
            return reverse(f'{name}-list')
        return reverse(f'{name}-detail', args=[pk])

import pytest
import unittest
from django.urls import reverse
from rest_framework import status
from .base import APITestMixin

# List of router basename for each core model viewset.
# These should match the basename used in api/urls.py router registration.
MODEL_BASENAMES = [
    "artifacts",
    "artifactrelations",
    "artifactroles",
    "classifications",
    "contributionroles",
    "datadomains",
    "datasources",
    "datasourceaccessevents",
    "datasourceattachments",
    "datasourcecontributions",
    "datasourcedomains",
    "datasourcefields",
    "datasourceorganizations",
    "datasourcepermissionevents",
    "datasourcepermissiongrants",
    "datasourcerelations",
    "datasourceresponsibilityassignments",
    "datasourcestructures",
    "datasourcetypes",
    "glossaries",
    "glossaryterms",
    "governanceroles",
    "licences",
    "organizations",
    "publicsharelinks",
    "tags",
    "users",
    "visibilitylevels",
]
from rest_framework.test import APITestCase

class TestCoreModelsCRUD(APITestMixin, APITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        # Optionally create any required related objects here.

    def _test_list_endpoint(self, basename):
        self.client.force_authenticate(user=None)
        # Unauthenticated should be denied
        response = self.client.get(self.get_endpoint(basename))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

        # Authenticated regular user can list
        client = self.auth_client(self.user)
        response = client.get(self.get_endpoint(basename))
        assert response.status_code == status.HTTP_200_OK

        # Staff can list
        client = self.auth_client(self.staff)
        response = client.get(self.get_endpoint(basename))
        assert response.status_code == status.HTTP_200_OK

        # Admin can list
        client = self.auth_client(self.admin)
        response = client.get(self.get_endpoint(basename))
        assert response.status_code == status.HTTP_200_OK

    def test_all_models_list(self):
        for basename in MODEL_BASENAMES:
            self._test_list_endpoint(basename)

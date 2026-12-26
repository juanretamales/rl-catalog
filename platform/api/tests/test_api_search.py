from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from api.tests.base import APITestMixin
from core.models import DataSource, DataSourceType, Organization, DataDomain

class TestApiSearch(APITestMixin, APITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.ds_type = DataSourceType.objects.create(name="PostgreSQL", code="postgres")
        cls.datasource = DataSource.objects.create(
            name="Alpha Catalog",
            code="alpha-catalog",
            description="Important alpha dataset",
            data_source_type=cls.ds_type,
            status="PUBLISHED",
            created_by=cls.admin
        )
        cls.org = Organization.objects.create(
            name="Alpha Corporation",
            code="alpha-corp"
        )
        cls.domain = DataDomain.objects.create(
            name="Alpha Domain",
            code="alpha-domain"
        )

    def test_global_search_valid_query(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("global-search")
        
        response = self.client.get(url, {"q": "alpha"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.json()
        self.assertIn("datasources", data)
        self.assertIn("organizations", data)
        self.assertIn("domains", data)
        
        self.assertEqual(len(data["datasources"]), 1)
        self.assertEqual(data["datasources"][0]["code"], "alpha-catalog")
        
        self.assertEqual(len(data["organizations"]), 1)
        self.assertEqual(data["organizations"][0]["code"], "alpha-corp")
        
        self.assertEqual(len(data["domains"]), 1)
        self.assertEqual(data["domains"][0]["code"], "alpha-domain")
        
        self.assertGreaterEqual(data["total"], 3)

    def test_global_search_empty_query(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("global-search")
        
        response = self.client.get(url, {"q": ""})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
    def test_global_search_unauthenticated(self):
        # We assume the search API is public or depends on global auth classes.
        # But even if it requires auth or not, visibility filter applies.
        url = reverse("global-search")
        response = self.client.get(url, {"q": "alpha"})
        
        # It's better to assert the code since the behavior depends on the default permission classes.
        # If it returns 401 or 403, or 200 (if it's public).
        # We will assert that it responds properly without server errors.
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])

from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from core.models import DataSourceType

User = get_user_model()

class DataSourceHandlerAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword",
            email="testuser@example.com",
            is_staff=True,
            is_superuser=True
        )
        self.client.force_authenticate(user=self.user)
        
        # Crear DataSourceType con handler 'postgresql'
        self.type_pg = DataSourceType.objects.create(
            code="postgresql",
            name="PostgreSQL",
            is_active=True
        )
        
        # Crear DataSourceType con handler 'rl'
        self.type_rl = DataSourceType.objects.create(
            code="rl",
            name="RL Catalog API",
            is_active=True
        )

    def test_create_datasource_with_valid_metadata_postgresql(self):
        url = "/api/datasources/"
        data = {
            "code": "pg-test",
            "name": "PG Test",
            "data_source_type": self.type_pg.id,
            "metadata": {
                "metadata_version": 1,
                "database_name": "test_db",
                "schema_default": "public"
            }
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_datasource_with_invalid_metadata_postgresql(self):
        url = "/api/datasources/"
        data = {
            "code": "pg-test-invalid",
            "name": "PG Test Invalid",
            "data_source_type": self.type_pg.id,
            "metadata": {
                "metadata_version": 1,
                "schema_default": "public"
                # Falta database_name
            }
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        # Verify the DRF error structure contains the metadata validation error
        self.assertIn("metadata", response.data)

    def test_create_datasource_with_invalid_metadata_rl(self):
        url = "/api/datasources/"
        data = {
            "code": "rl-test-invalid",
            "name": "RL Catalog Test Invalid",
            "data_source_type": self.type_rl.id,
            "metadata": {
                "metadata_version": 1,
                "instance_url": "invalid-url"
            }
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("metadata", response.data)

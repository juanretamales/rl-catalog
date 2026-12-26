from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from core.models import DataSourceType, DataSource, VisibilityLevel

User = get_user_model()

class PanelDataSourceHandlerTests(TestCase):
    def setUp(self):
        # Crear usuario staff
        self.user = User.objects.create_user(
            username="paneladmin",
            password="testpassword",
            email="admin@example.com",
            is_staff=True,
            is_superuser=True
        )
        self.client.force_login(self.user)
        
        self.visibility_level = VisibilityLevel.objects.create(
            code="public",
            name="Public"
        )

        # Crear tipos de DataSource
        self.type_pg = DataSourceType.objects.create(
            code="postgresql",
            name="PostgreSQL",
            is_active=True
        )
        self.type_rl = DataSourceType.objects.create(
            code="rl",
            name="RL Catalog API",
            is_active=True
        )

    def test_panel_create_datasource_valid_postgresql(self):
        url = reverse("panel_datasource_create")
        data = {
            "code": "pg-panel-valid",
            "name": "PG Panel Valid",
            "description": "Test Description",
            "visibility_level": self.visibility_level.code,
            "data_source_type": self.type_pg.id,
            "status": "DRAFT",
            "metadata": '{"metadata_version": 1, "database_name": "test_db", "schema_default": "public"}'
        }
        
        response = self.client.post(url, data)
        # Should redirect to list on success
        self.assertEqual(response.status_code, 302)
        self.assertTrue(DataSource.objects.filter(name="PG Panel Valid").exists())

    def test_panel_create_datasource_invalid_postgresql(self):
        url = reverse("panel_datasource_create")
        data = {
            "code": "pg-panel-invalid",
            "name": "PG Panel Invalid",
            "description": "Test Description",
            "visibility_level": self.visibility_level.code,
            "data_source_type": self.type_pg.id,
            "status": "DRAFT",
            "metadata": '{"metadata_version": 1, "schema_default": "public"}' # missing database_name
        }
        
        response = self.client.post(url, data)
        # Should return 200 and show error message
        self.assertEqual(response.status_code, 200)
        self.assertFalse(DataSource.objects.filter(code="pg-panel-invalid").exists())
        self.assertContains(response, "is a required property")

    def test_panel_create_datasource_invalid_rl_url(self):
        url = reverse("panel_datasource_create")
        data = {
            "code": "rl-panel-invalid",
            "name": "RL Catalog Panel Invalid",
            "description": "Test Description",
            "visibility_level": self.visibility_level.code,
            "data_source_type": self.type_rl.id,
            "status": "DRAFT",
            "metadata": '{"metadata_version": 1, "instance_url": "invalid-url"}' # invalid url
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(DataSource.objects.filter(code="rl-panel-invalid").exists())
        self.assertContains(response, "does not match")

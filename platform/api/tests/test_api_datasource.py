"""
Tests de API para el endpoint de DataSources (/api/datasources/).

Capa: api.tests.test_api_datasource
Propósito: Validar que el endpoint central del catálogo responda correctamente operaciones CRUD,
filtros y permisos de acceso en un ambiente aislado.
"""

from rest_framework import status
from rest_framework.test import APITestCase

from api.tests.base import APITestMixin
from core.models import (
    DataSource,
    DataSourceType,
    Organization,
    DataDomain,
)


class DataSourceAPITestCase(APITestMixin, APITestCase):
    """Suite de pruebas para el endpoint REST de DataSource."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.ds_type = DataSourceType.objects.create(name="PostgreSQL", code="postgres")
        cls.org = Organization.objects.create(name="Finanzas", code="FIN")
        cls.domain = DataDomain.objects.create(name="Riesgo", code="RSK")

        cls.datasource_active = DataSource.objects.create(
            name="Catálogo de Clientes",
            code="DS-CLIENTES",
            status=DataSource.Status.PUBLISHED,
            data_source_type=cls.ds_type,
            created_by=cls.admin,
        )

        cls.datasource_draft = DataSource.objects.create(
            name="Transacciones 2026 (Borrador)",
            code="DS-TX-DRAFT",
            status=DataSource.Status.DRAFT,
            data_source_type=cls.ds_type,
            created_by=cls.admin,
        )

    def test_list_datasources(self):
        """Verifica que un usuario autenticado pueda listar los DataSources."""
        client = self.auth_client(self.user)
        url = self.get_endpoint("datasources")
        response = client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data.get("results", response.data) if isinstance(response.data, dict) else response.data
        self.assertGreaterEqual(len(results), 1)

    def test_retrieve_datasource_detail(self):
        """Verifica la consulta detallada de un DataSource por ID."""
        client = self.auth_client(self.user)
        url = self.get_endpoint("datasources", pk=self.datasource_active.pk)
        response = client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Catálogo de Clientes")
        self.assertEqual(response.data["code"], "DS-CLIENTES")

    def test_create_datasource_admin(self):
        """Verifica que un usuario staff/admin pueda crear un nuevo DataSource."""
        client = self.auth_client(self.admin)
        url = self.get_endpoint("datasources")
        payload = {
            "name": "Pipeline Facturación Diaria",
            "code": "DS-FACT-DIARIA",
            "status": "PUBLISHED",
            "data_source_type": self.ds_type.pk,
            "organizations": [self.org.pk],
            "data_domains": [self.domain.pk],
            "description": "Pipeline automatizado de facturación.",
        }

        response = client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["code"], "DS-FACT-DIARIA")
        self.assertTrue(DataSource.objects.filter(code="DS-FACT-DIARIA").exists())

    def test_update_datasource(self):
        """Verifica la actualización parcial de un DataSource."""
        client = self.auth_client(self.admin)
        url = self.get_endpoint("datasources", pk=self.datasource_active.pk)
        payload = {"name": "Catálogo Maestro de Clientes Corp"}

        response = client.patch(url, payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.datasource_active.refresh_from_db()
        self.assertEqual(self.datasource_active.name, "Catálogo Maestro de Clientes Corp")

    def test_delete_datasource(self):
        """Verifica que la eliminación por API realice la baja lógica (soft delete) y física (hard delete)."""
        client = self.auth_client(self.admin)
        ds_to_delete = DataSource.objects.create(
            name="Temporal Borrar",
            code="DS-TEMP-DEL",
            status=DataSource.Status.DRAFT,
            data_source_type=self.ds_type,
            created_by=self.admin,
        )
        url = self.get_endpoint("datasources", pk=ds_to_delete.pk)

        # 1. Soft delete por defecto (política de CoreModelViewSet)
        response = client.delete(url)
        self.assertIn(response.status_code, (status.HTTP_204_NO_CONTENT, status.HTTP_200_OK))
        ds_to_delete.refresh_from_db()
        self.assertEqual(ds_to_delete.status, DataSource.Status.DELETED)

        # 2. Hard delete de objeto ya marcado como DELETED (requiere include_deleted=true para resolver el objeto)
        response_hard = client.delete(f"{url}?hard=true&include_deleted=true")
        self.assertIn(response_hard.status_code, (status.HTTP_204_NO_CONTENT, status.HTTP_200_OK))
        self.assertFalse(DataSource.objects.filter(pk=ds_to_delete.pk).exists())

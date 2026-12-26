"""
Tests de API para estructuras y campos (/api/datasourcestructures/ y /api/datasourcefields/).

Capa: api.tests.test_api_structure
Propósito: Validar que los endpoints de metadatos técnicos de estructuras y columnas
respondan correctamente operaciones CRUD, filtros y actualización de metadatos/DDL.
"""

from rest_framework import status
from rest_framework.test import APITestCase

from api.tests.base import APITestMixin
from core.models import (
    DataSource,
    DataSourceType,
    DataSourceStructure,
    DataSourceField,
)


class StructureAndFieldAPITestCase(APITestMixin, APITestCase):
    """Suite de pruebas para los endpoints REST de DataSourceStructure y DataSourceField."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.ds_type = DataSourceType.objects.create(name="PostgreSQL", code="postgres")
        cls.datasource = DataSource.objects.create(
            name="Catálogo de Ventas",
            code="DS-VENTAS",
            status=DataSource.Status.PUBLISHED,
            data_source_type=cls.ds_type,
            created_by=cls.admin,
        )

        cls.structure = DataSourceStructure.objects.create(
            datasource=cls.datasource,
            name="ordenes",
            display_name="Órdenes de Compra",
            kind=DataSourceStructure.Kind.TABLE,
            path="public.ordenes",
            status=DataSourceStructure.Status.ACTIVE,
            current_version="v1.0.0",
        )

        cls.field_pk = DataSourceField.objects.create(
            structure=cls.structure,
            name="id",
            display_name="ID",
            data_type=DataSourceField.DataType.INTEGER,
            is_primary_key=True,
            is_nullable=False,
            source_description="PK de orden",
        )

        cls.field_total = DataSourceField.objects.create(
            structure=cls.structure,
            name="total",
            display_name="Total Compra",
            data_type=DataSourceField.DataType.FLOAT,
            is_nullable=False,
            description="Monto neto facturado",
            source_description="total_amt",
        )

    def test_list_structures(self):
        """Verifica listar estructuras de datos asociadas al catálogo."""
        client = self.auth_client(self.user)
        url = self.get_endpoint("datasourcestructures")
        response = client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data.get("results", response.data) if isinstance(response.data, dict) else response.data
        self.assertGreaterEqual(len(results), 1)

    def test_create_structure(self):
        """Verifica la creación de una nueva tabla/vista mediante la API."""
        client = self.auth_client(self.admin)
        url = self.get_endpoint("datasourcestructures")
        payload = {
            "datasource": self.datasource.pk,
            "name": "detalle_ordenes",
            "display_name": "Detalle de Ítems",
            "kind": "TABLE",
            "path": "public.detalle_ordenes",
            "current_version": "v1.0.0",
        }

        response = client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["name"], "detalle_ordenes")
        self.assertTrue(DataSourceStructure.objects.filter(name="detalle_ordenes").exists())

    def test_list_fields_for_structure(self):
        """Verifica la consulta de columnas de una estructura."""
        client = self.auth_client(self.user)
        url = self.get_endpoint("datasourcefields")
        response = client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data.get("results", response.data) if isinstance(response.data, dict) else response.data
        self.assertGreaterEqual(len(results), 2)

    def test_create_field_with_source_description(self):
        """Verifica que al crear un campo se almacene el comentario DDL (source_description)."""
        client = self.auth_client(self.admin)
        url = self.get_endpoint("datasourcefields")
        payload = {
            "structure": self.structure.pk,
            "name": "fecha_creacion",
            "display_name": "Fecha de Creación",
            "data_type": "DATETIME",
            "source_description": "created_at timestamp without tz",
            "is_nullable": False,
        }

        response = client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["source_description"], "created_at timestamp without tz")

    def test_update_field_governance_documentation(self):
        """Verifica que se pueda actualizar la descripción de negocio de un campo sin alterar el comentario técnico."""
        client = self.auth_client(self.admin)
        url = self.get_endpoint("datasourcefields", pk=self.field_total.pk)
        payload = {
            "description": "Monto total antes de impuestos (Regla Finanzas 2026)."
        }

        response = client.patch(url, payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.field_total.refresh_from_db()
        self.assertEqual(self.field_total.description, "Monto total antes de impuestos (Regla Finanzas 2026).")
        self.assertEqual(self.field_total.source_description, "total_amt")

"""
Tests de API para el endpoint de Dominios de Datos (/api/datadomains/).

Capa: api.tests.test_api_datadomain
Propósito: Validar que el endpoint de dominios temáticos de gobernanza responda correctamente
operaciones CRUD y filtros en un ambiente aislado.
"""

from rest_framework import status
from rest_framework.test import APITestCase

from api.tests.base import APITestMixin
from core.models import DataDomain


class DataDomainAPITestCase(APITestMixin, APITestCase):
    """Suite de pruebas para el endpoint REST de DataDomain."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.domain = DataDomain.objects.create(
            name="Dominio Comercial",
            code="COMERCIAL",
            description="Activos de clientes, ventas y puntos de contacto.",
            status=DataDomain.Status.ACTIVE,
        )

    def test_list_datadomains(self):
        """Verifica que un usuario autenticado pueda listar dominios."""
        client = self.auth_client(self.user)
        url = self.get_endpoint("datadomains")
        response = client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data.get("results", response.data) if isinstance(response.data, dict) else response.data
        self.assertGreaterEqual(len(results), 1)

    def test_create_datadomain_admin(self):
        """Verifica la creación de un nuevo dominio de datos."""
        client = self.auth_client(self.admin)
        url = self.get_endpoint("datadomains")
        payload = {
            "name": "Dominio Logística y Distribución",
            "code": "LOGISTICA",
            "description": "Cadena de suministro y despachos.",
            "status": "ACTIVE",
        }

        response = client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["code"], "LOGISTICA")
        self.assertTrue(DataDomain.objects.filter(code="LOGISTICA").exists())

    def test_update_datadomain(self):
        """Verifica la edición de la descripción de un dominio."""
        client = self.auth_client(self.admin)
        url = self.get_endpoint("datadomains", pk=self.domain.pk)
        payload = {"name": "Dominio Comercial y Marketing"}

        response = client.patch(url, payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.domain.refresh_from_db()
        self.assertEqual(self.domain.name, "Dominio Comercial y Marketing")

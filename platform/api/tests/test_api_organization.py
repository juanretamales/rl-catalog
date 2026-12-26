"""
Tests de API para el endpoint de Organizaciones (/api/organizations/).

Capa: api.tests.test_api_organization
Propósito: Validar que el endpoint de unidades organizacionales responda correctamente
operaciones CRUD, jerarquía padre-hijo y árbol organizacional en un ambiente aislado.
"""

from rest_framework import status
from rest_framework.test import APITestCase

from api.tests.base import APITestMixin
from core.models import Organization


class OrganizationAPITestCase(APITestMixin, APITestCase):
    """Suite de pruebas para el endpoint REST de Organization."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.org_parent = Organization.objects.create(
            name="Gerencia de Tecnología",
            code="GT",
            status=Organization.Status.ACTIVE,
        )
        cls.org_child = Organization.objects.create(
            name="Subgerencia de Datos e Inteligencia",
            code="DATOS",
            parent=cls.org_parent,
            status=Organization.Status.ACTIVE,
        )

    def test_list_organizations(self):
        """Verifica que un usuario autenticado pueda listar las organizaciones."""
        client = self.auth_client(self.user)
        url = self.get_endpoint("organizations")
        response = client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data.get("results", response.data) if isinstance(response.data, dict) else response.data
        self.assertGreaterEqual(len(results), 2)

    def test_create_organization_admin(self):
        """Verifica que un administrador pueda crear una nueva organización."""
        client = self.auth_client(self.admin)
        url = self.get_endpoint("organizations")
        payload = {
            "name": "Dirección de Riesgos",
            "code": "RIESGO",
            "status": "ACTIVE",
            "parent": self.org_parent.pk,
        }

        response = client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["code"], "RIESGO")
        self.assertTrue(Organization.objects.filter(code="RIESGO").exists())

    def test_retrieve_organization_detail(self):
        """Verifica el detalle de una organización."""
        client = self.auth_client(self.user)
        url = self.get_endpoint("organizations", pk=self.org_parent.pk)
        response = client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Gerencia de Tecnología")

    def test_organization_tree_endpoint(self):
        """Verifica que el endpoint de árbol jerárquico responda correctamente."""
        client = self.auth_client(self.user)
        response = client.get("/api/organizations/tree/")
        self.assertIn(response.status_code, (status.HTTP_200_OK, status.HTTP_204_NO_CONTENT))

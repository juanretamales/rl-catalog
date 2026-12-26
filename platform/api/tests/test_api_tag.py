"""
Tests de API para el endpoint de Etiquetas (/api/tags/).

Capa: api.tests.test_api_tag
Propósito: Validar que el endpoint de tags permita listar, crear, actualizar
y filtrar etiquetas flexibles del catálogo en un entorno aislado.
"""

from rest_framework import status
from rest_framework.test import APITestCase

from api.tests.base import APITestMixin
from core.models import Tag


class TagAPITestCase(APITestMixin, APITestCase):
    """Suite de pruebas para el endpoint REST de Tags."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.tag1 = Tag.objects.create(
            name="produccion",
            description="Activos que operan en ambiente productivo.",
            status=Tag.Status.ACTIVE,
        )

        cls.tag2 = Tag.objects.create(
            name="analitica",
            description="Fuentes destinadas a modelos de datos y BI.",
            status=Tag.Status.ACTIVE,
        )

    def test_list_tags(self):
        """Verifica que cualquier usuario autenticado pueda listar las etiquetas."""
        client = self.auth_client(self.user)
        url = self.get_endpoint("tags")
        response = client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data.get("results", response.data) if isinstance(response.data, dict) else response.data
        self.assertGreaterEqual(len(results), 2)

    def test_retrieve_tag_detail(self):
        """Verifica la consulta del detalle de una etiqueta."""
        client = self.auth_client(self.user)
        url = self.get_endpoint("tags", pk=self.tag1.pk)
        response = client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "produccion")

    def test_create_tag_staff(self):
        """Verifica que un usuario staff/admin pueda crear una nueva etiqueta."""
        client = self.auth_client(self.staff)
        url = self.get_endpoint("tags")
        payload = {
            "name": "regulatorio",
            "description": "Datos requeridos por entidades fiscalizadoras.",
            "status": "ACTIVE",
        }

        response = client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["name"], "regulatorio")
        self.assertTrue(Tag.objects.filter(name="regulatorio").exists())

    def test_update_tag(self):
        """Verifica la actualización de la descripción de una etiqueta."""
        client = self.auth_client(self.staff)
        url = self.get_endpoint("tags", pk=self.tag2.pk)
        payload = {"description": "Fuentes para BI, Machine Learning y Data Science."}

        response = client.patch(url, payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.tag2.refresh_from_db()
        self.assertEqual(self.tag2.description, "Fuentes para BI, Machine Learning y Data Science.")

"""
Tests de API para los endpoints de Glosarios y Términos de Negocio.

Endpoints cubiertos:
- /api/glossaries/
- /api/glossaryterms/

Capa: api.tests.test_api_glossary
Propósito: Validar el ciclo de vida, consulta, creación, actualización y baja
de glosarios institucionales y sus términos asociados en un ambiente aislado.
"""

from rest_framework import status
from rest_framework.test import APITestCase

from api.tests.base import APITestMixin
from core.models import Glossary, GlossaryTerm


class GlossaryAPITestCase(APITestMixin, APITestCase):
    """Suite de pruebas para los endpoints de Glosario y Términos."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.glossary = Glossary.objects.create(
            name="Glosario Institucional Financiero",
            code="GLOS_FIN_CORP",
            description="Términos y definiciones del dominio contable y financiero.",
            status=Glossary.Status.ACTIVE,
            owner=cls.admin,
        )

        cls.term = GlossaryTerm.objects.create(
            glossary=cls.glossary,
            name="EBITDA Ajustado",
            code="GLOS_FIN_EBITDA",
            definition="Beneficio antes de intereses, impuestos, depreciaciones y amortizaciones normalizado.",
            status=GlossaryTerm.Status.ACTIVE,
        )

    def test_list_glossaries(self):
        """Verifica que un usuario autenticado pueda listar los glosarios."""
        client = self.auth_client(self.user)
        url = self.get_endpoint("glossaries")
        response = client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data.get("results", response.data) if isinstance(response.data, dict) else response.data
        self.assertGreaterEqual(len(results), 1)

    def test_retrieve_glossary_detail(self):
        """Verifica la consulta detallada de un glosario."""
        client = self.auth_client(self.user)
        url = self.get_endpoint("glossaries", pk=self.glossary.pk)
        response = client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], "GLOS_FIN_CORP")
        self.assertEqual(response.data["name"], "Glosario Institucional Financiero")

    def test_create_glossary_admin(self):
        """Verifica la creación de un nuevo glosario por parte de un administrador."""
        client = self.auth_client(self.admin)
        url = self.get_endpoint("glossaries")
        payload = {
            "name": "Glosario de Ciberseguridad",
            "code": "GLOS_SEC",
            "description": "Definiciones de controles y amenazas de seguridad.",
            "status": "ACTIVE",
        }

        response = client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["code"], "GLOS_SEC")
        self.assertTrue(Glossary.objects.filter(code="GLOS_SEC").exists())

    def test_update_glossary(self):
        """Verifica la actualización de un glosario."""
        client = self.auth_client(self.admin)
        url = self.get_endpoint("glossaries", pk=self.glossary.pk)
        payload = {"name": "Glosario Financiero y de Tesorería"}

        response = client.patch(url, payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.glossary.refresh_from_db()
        self.assertEqual(self.glossary.name, "Glosario Financiero y de Tesorería")

    def test_list_glossary_terms(self):
        """Verifica listar términos de negocio."""
        client = self.auth_client(self.user)
        url = self.get_endpoint("glossaryterms")
        response = client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data.get("results", response.data) if isinstance(response.data, dict) else response.data
        self.assertGreaterEqual(len(results), 1)

    def test_create_glossary_term(self):
        """Verifica la creación de un nuevo término dentro de un glosario."""
        client = self.auth_client(self.admin)
        url = self.get_endpoint("glossaryterms")
        payload = {
            "glossary": self.glossary.pk,
            "name": "Margen Operacional",
            "code": "GLOS_FIN_MARGEN_OP",
            "definition": "Ratio financiero que mide el porcentaje de utilidad obtenida.",
            "status": "ACTIVE",
        }

        response = client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["name"], "Margen Operacional")
        self.assertTrue(GlossaryTerm.objects.filter(code="GLOS_FIN_MARGEN_OP").exists())

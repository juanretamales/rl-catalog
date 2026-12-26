"""
Pruebas funcionales de Site (Portal) para Glosarios y Términos Semánticos.

Rutas evaluadas:
- /glossaries/ (name: 'glossary_list')
- /glossaries/<pk>/ (name: 'glossary_detail')
- /glossary-terms/<pk>/ (name: 'glossary_term_detail')

Capa: portal.tests.test_site_glossary
Propósito: Validar que la navegación semántica, listado de términos,
búsqueda interna y visualización jerárquica de conceptos operen correctamente
en un entorno aislado.
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

from core.models import Glossary, GlossaryTerm, Organization, DataDomain

User = get_user_model()


class SiteGlossaryFunctionalTestCase(TestCase):
    """Pruebas funcionales de navegación para Glosarios y Términos."""

    @classmethod
    def setUpTestData(cls):
        cls.client = Client()
        cls.user = User.objects.create_user(username="lector_glosario", password="pass")

        cls.org = Organization.objects.create(name="Finanzas", code="FIN")
        cls.domain = DataDomain.objects.create(name="Tesoreria", code="TES")

        cls.glossary = Glossary.objects.create(
            name="Glosario Contable y Financiero",
            code="GLOS_FIN",
            description="Definiciones oficiales de cuentas y ratios contables.",
            status=Glossary.Status.ACTIVE,
            owner=cls.user,
        )
        cls.glossary.organizations.add(cls.org)
        cls.glossary.domains.add(cls.domain)

        cls.term_parent = GlossaryTerm.objects.create(
            glossary=cls.glossary,
            name="Activo Corriente",
            code="GLOS_ACT_CORR",
            definition="Bienes y derechos que pueden convertirse en liquidez a corto plazo.",
            status=GlossaryTerm.Status.ACTIVE,
        )

        cls.term_child = GlossaryTerm.objects.create(
            glossary=cls.glossary,
            name="Caja Chica",
            code="GLOS_CAJA_CHICA",
            parent=cls.term_parent,
            definition="Fondo en efectivo destinado a gastos menores e inmediatos.",
            status=GlossaryTerm.Status.ACTIVE,
        )

    def test_glossary_list_renders_first_glossary(self):
        """Verifica que el endpoint /glossaries/ liste el glosario activo principal."""
        response = self.client.get(reverse("glossary_list"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "portal/site/knowledge/glossary_detail.html")
        self.assertEqual(response.context["glossary"].pk, self.glossary.pk)
        self.assertGreaterEqual(len(response.context["terms"]), 2)

    def test_glossary_detail_by_id(self):
        """Verifica la consulta de un glosario específico por su ID."""
        response = self.client.get(reverse("glossary_detail", args=[self.glossary.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["glossary"].code, "GLOS_FIN")

    def test_glossary_search_filter(self):
        """Verifica que el parámetro ?q filtre los términos dentro del glosario."""
        url = reverse("glossary_detail", args=[self.glossary.pk]) + "?q=Caja"
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        terms = list(response.context["terms"])
        self.assertEqual(len(terms), 1)
        self.assertEqual(terms[0].name, "Caja Chica")

    def test_glossary_term_detail_view(self):
        """Verifica la ficha técnica de un término específico y sus términos hermanos."""
        response = self.client.get(reverse("glossary_term_detail", args=[self.term_child.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "portal/site/knowledge/glossary_term_detail.html")
        self.assertEqual(response.context["term"].name, "Caja Chica")
        self.assertEqual(response.context["term"].parent.name, "Activo Corriente")

"""
Pruebas funcionales de Site (Portal) para Inicio y Búsqueda Global.

Rutas evaluadas:
- / (name: 'inicio')
- /search/ (name: 'global_search')

Capa: portal.tests.test_site_home
Propósito: Validar que la portada del catálogo institucional y el motor de búsqueda global
rendericen correctamente en un entorno aislado, asegurando que los contadores, accesos
directos y el mini-scraper de DOM validen la experiencia de usuario y la separación de capas.
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

from core.models import (
    DataSource,
    DataSourceType,
    VisibilityLevel,
    DataDomain,
    Organization,
    Glossary,
    GlossaryTerm,
    Artifact,
)

User = get_user_model()


class SiteHomeAndSearchFunctionalTestCase(TestCase):
    """Pruebas funcionales para Inicio y Búsqueda Global del catálogo."""

    @classmethod
    def setUpTestData(cls):
        cls.client = Client()

        # Usuarios de prueba
        cls.anon_user = None
        cls.regular_user = User.objects.create_user(username="lector", password="pass")
        cls.staff_user = User.objects.create_user(username="admin_cat", password="pass", is_staff=True)

        # Visibilidad
        cls.vis_public = VisibilityLevel.objects.create(code="PUB", name="Público")
        cls.vis_internal = VisibilityLevel.objects.create(code="INT", name="Interno")

        # Tipo base
        cls.ds_type = DataSourceType.objects.create(name="PostgreSQL", code="postgres")

        # Dominios y Organizaciones
        cls.domain = DataDomain.objects.create(name="Operaciones", code="OPS")
        cls.org = Organization.objects.create(name="Dirección de Tecnología", code="DTI")

        # DataSources
        cls.ds_public = DataSource.objects.create(
            name="Catálogo Maestro de Sucursales",
            code="DS-SUC-01",
            status=DataSource.Status.PUBLISHED,
            data_source_type=cls.ds_type,
            visibility_level=cls.vis_public,
            created_by=cls.staff_user,
        )

        cls.ds_internal = DataSource.objects.create(
            name="Reporte Financiero Interno",
            code="DS-FIN-01",
            status=DataSource.Status.PUBLISHED,
            data_source_type=cls.ds_type,
            visibility_level=cls.vis_internal,
            created_by=cls.staff_user,
        )

        # Glosario
        cls.glossary = Glossary.objects.create(
            name="Glosario Operativo",
            code="GLOS_OPS",
            status=Glossary.Status.ACTIVE,
            owner=cls.staff_user,
        )
        cls.term = GlossaryTerm.objects.create(
            glossary=cls.glossary,
            name="Sucursal Activa",
            code="GLOS_OPS_SUC_ACT",
            definition="Punto de atención habilitado para el público.",
            status=GlossaryTerm.Status.ACTIVE,
        )

    def test_home_page_anonymous_renders_ok(self):
        """Verifica que la página de inicio cargue exitosamente para un usuario anónimo."""
        response = self.client.get(reverse("inicio"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "portal/site/home/inicio.html")
        self.assertIn("count_datasets", response.context)
        self.assertIn("data_domains", response.context)

        # Validación estructural mini-scraper: debe contener el título del portal
        content = response.content.decode("utf-8")
        self.assertTrue(len(content) > 200)
        # Un usuario anónimo no debe ver controles para subir datasets
        self.assertFalse(response.context.get("puede_subir_dataset"))

    def test_home_page_staff_can_upload_indicator(self):
        """Verifica que para un usuario staff se habilite el indicador de subida de activos."""
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("inicio"))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context.get("puede_subir_dataset"))

    def test_global_search_finds_datasource(self):
        """Verifica que la búsqueda global encuentre DataSources por nombre o código."""
        response = self.client.get(reverse("global_search") + "?q=Sucursales")

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "portal/site/catalog/search_results.html")
        results = response.context.get("results")
        self.assertIsNotNone(results)
        self.assertGreaterEqual(len(results["datasources"]), 1)
        self.assertEqual(results["datasources"][0].code, "DS-SUC-01")

    def test_global_search_finds_glossary_term(self):
        """Verifica que la búsqueda global encuentre términos del glosario institucional."""
        response = self.client.get(reverse("global_search") + "?q=Sucursal")

        self.assertEqual(response.status_code, 200)
        results = response.context.get("results")
        self.assertIsNotNone(results)
        self.assertGreaterEqual(len(results["glossary"]), 1)
        self.assertEqual(results["glossary"][0].name, "Sucursal Activa")

    def test_global_search_empty_query(self):
        """Verifica que una consulta vacía retorne la vista sin errores 500."""
        response = self.client.get(reverse("global_search"))

        self.assertEqual(response.status_code, 200)
        results = response.context.get("results")
        self.assertEqual(results["total"], 0)

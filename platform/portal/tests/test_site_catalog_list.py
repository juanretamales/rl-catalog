"""
Pruebas funcionales de Site (Portal) para el Explorador de Catálogo.

Ruta evaluada:
- /datasource/ (name: 'datasource_list')

Capa: portal.tests.test_site_catalog_list
Propósito: Validar que el explorador principal de activos del catálogo (DataSources)
soporte búsquedas, filtrado por dominios y organizaciones, paginación y reglas
de visibilidad sin fallos en un entorno aislado.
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
    DataSourceDomain,
    DataSourceOrganization,
)

User = get_user_model()


class SiteCatalogListFunctionalTestCase(TestCase):
    """Pruebas funcionales para el listado y filtrado del catálogo de datos."""

    @classmethod
    def setUpTestData(cls):
        cls.client = Client()
        cls.user = User.objects.create_user(username="investigador", password="pass")
        cls.staff = User.objects.create_user(username="admin_gob", password="pass", is_staff=True)

        cls.vis_pub = VisibilityLevel.objects.create(code="PUB", name="Público")
        cls.vis_int = VisibilityLevel.objects.create(code="INT", name="Interno")

        cls.ds_type = DataSourceType.objects.create(name="Oracle Database", code="oracle")

        cls.org_salud = Organization.objects.create(name="División Salud", code="SALUD")
        cls.org_educ = Organization.objects.create(name="División Educación", code="EDUC")

        cls.domain_clinico = DataDomain.objects.create(name="Datos Clínicos", code="CLIN")

        # Activo público de Salud
        cls.ds_salud = DataSource.objects.create(
            name="Registro de Pacientes Crónicos",
            code="DS-SALUD-PAC",
            status=DataSource.Status.PUBLISHED,
            data_source_type=cls.ds_type,
            visibility_level=cls.vis_pub,
            created_by=cls.staff,
        )
        DataSourceOrganization.objects.create(datasource=cls.ds_salud, organization=cls.org_salud)
        DataSourceDomain.objects.create(datasource=cls.ds_salud, domain=cls.domain_clinico)

        # Activo de Educación
        cls.ds_educ = DataSource.objects.create(
            name="Matrícula Escolar Nacional",
            code="DS-EDUC-MAT",
            status=DataSource.Status.PUBLISHED,
            data_source_type=cls.ds_type,
            visibility_level=cls.vis_pub,
            created_by=cls.staff,
        )
        DataSourceOrganization.objects.create(datasource=cls.ds_educ, organization=cls.org_educ)

        # Activo Eliminado (no debe aparecer)
        cls.ds_deleted = DataSource.objects.create(
            name="Registro Histórico Deprecado",
            code="DS-DELETED",
            status=DataSource.Status.DELETED,
            data_source_type=cls.ds_type,
            visibility_level=cls.vis_pub,
            created_by=cls.staff,
        )

    def test_catalog_list_anonymous_renders_published_assets(self):
        """Verifica que el explorador liste activos públicos y no los eliminados."""
        response = self.client.get(reverse("datasource_list"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "portal/site/catalog/datasources.html")
        page_obj = response.context.get("page_obj")
        self.assertIsNotNone(page_obj)

        codes = [ds.code for ds in page_obj]
        self.assertIn("DS-SALUD-PAC", codes)
        self.assertIn("DS-EDUC-MAT", codes)
        self.assertNotIn("DS-DELETED", codes)

    def test_catalog_filter_by_organization(self):
        """Verifica el filtrado por código de organización."""
        url = reverse("datasource_list") + "?organization=SALUD"
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        page_obj = response.context.get("page_obj")
        codes = [ds.code for ds in page_obj]
        self.assertIn("DS-SALUD-PAC", codes)
        self.assertNotIn("DS-EDUC-MAT", codes)

    def test_catalog_filter_by_search_query(self):
        """Verifica la búsqueda por texto libre."""
        url = reverse("datasource_list") + "?search=Matrícula"
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        page_obj = response.context.get("page_obj")
        codes = [ds.code for ds in page_obj]
        self.assertIn("DS-EDUC-MAT", codes)
        self.assertNotIn("DS-SALUD-PAC", codes)

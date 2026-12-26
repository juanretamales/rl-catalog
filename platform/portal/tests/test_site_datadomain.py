from django.test import TestCase
from django.urls import reverse

from core.models import DataDomain, User


class SiteDataDomainVisibilityTests(TestCase):
    """
    Pruebas de visibilidad de DataDomain en `site`.

    El `site` debe mostrar dominios activos y publicos para usuarios normales,
    conservar acceso ampliado para staff y excluir dominios eliminados.
    """

    def setUp(self):
        self.staff_user = User.objects.create_user(
            username="domain_site_staff",
            password="pass",
            is_staff=True,
        )

    def test_anonymous_list_shows_only_public_active_datadomains(self):
        visible = DataDomain.objects.create(
            code="DOM-VISIBLE",
            name="Visible",
            status=DataDomain.Status.ACTIVE,
            is_public=True,
        )
        DataDomain.objects.create(
            code="DOM-PRIVATE",
            name="Privado",
            status=DataDomain.Status.ACTIVE,
            is_public=False,
        )
        DataDomain.objects.create(
            code="DOM-INACTIVE",
            name="Inactivo",
            status=DataDomain.Status.INACTIVE,
            is_public=True,
        )
        DataDomain.objects.create(
            code="DOM-DELETED",
            name="Eliminado",
            status=DataDomain.Status.DELETED,
            is_public=True,
        )

        response = self.client.get(reverse("datadomain_list"))

        self.assertContains(response, visible.name)
        self.assertNotContains(response, "Privado")
        self.assertNotContains(response, "Inactivo")
        self.assertNotContains(response, "Eliminado")

    def test_staff_list_can_see_inactive_and_private_but_not_deleted(self):
        self.client.force_login(self.staff_user)
        DataDomain.objects.create(
            code="DOM-ACTIVE",
            name="Activo",
            status=DataDomain.Status.ACTIVE,
            is_public=True,
        )
        DataDomain.objects.create(
            code="DOM-PRIVATE",
            name="Privado",
            status=DataDomain.Status.ACTIVE,
            is_public=False,
        )
        DataDomain.objects.create(
            code="DOM-INACTIVE",
            name="Inactivo",
            status=DataDomain.Status.INACTIVE,
            is_public=True,
        )
        DataDomain.objects.create(
            code="DOM-DELETED",
            name="Eliminado",
            status=DataDomain.Status.DELETED,
            is_public=True,
        )

        response = self.client.get(reverse("datadomain_list"))

        self.assertContains(response, "Activo")
        self.assertContains(response, "Privado")
        self.assertContains(response, "Inactivo")
        self.assertNotContains(response, "Eliminado")

    def test_anonymous_can_view_public_active_datadomain_detail(self):
        domain = DataDomain.objects.create(
            code="DOM-DETAIL",
            name="Detalle publico",
            status=DataDomain.Status.ACTIVE,
            is_public=True,
        )

        response = self.client.get(
            reverse("datadomain_details", kwargs={"code": domain.code})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, domain.name)

    def test_anonymous_cannot_view_private_datadomain_detail(self):
        domain = DataDomain.objects.create(
            code="DOM-PRIVATE-DETAIL",
            name="Detalle privado",
            status=DataDomain.Status.ACTIVE,
            is_public=False,
        )

        response = self.client.get(
            reverse("datadomain_details", kwargs={"code": domain.code})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Acceso denegado")
        self.assertNotContains(response, domain.name)

    def test_deleted_datadomain_detail_is_not_rendered_as_normal_detail(self):
        domain = DataDomain.objects.create(
            code="DOM-DELETED-DETAIL",
            name="Detalle eliminado",
            status=DataDomain.Status.DELETED,
            is_public=True,
        )

        response = self.client.get(
            reverse("datadomain_details", kwargs={"code": domain.code})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Acceso denegado")
        self.assertNotContains(response, domain.name)

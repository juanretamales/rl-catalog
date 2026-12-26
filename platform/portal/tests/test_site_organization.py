from django.test import TestCase
from django.urls import reverse

from core.models import Organization, User


class SiteOrganizationVisibilityTests(TestCase):
    """
    Pruebas de visibilidad de Organization en `site`.

    El `site` es la experiencia normal del catalogo. Debe ocultar elementos
    eliminados y aplicar visibilidad publica/estado sin exponer datos de
    administracion.
    """

    def setUp(self):
        self.staff_user = User.objects.create_user(
            username="site_staff",
            password="pass",
            is_staff=True,
        )

    def test_anonymous_list_shows_only_public_active_organizations(self):
        visible = Organization.objects.create(
            code="ORG-VISIBLE",
            name="Visible",
            status=Organization.Status.ACTIVE,
            is_public=True,
        )
        Organization.objects.create(
            code="ORG-PRIVATE",
            name="Privada",
            status=Organization.Status.ACTIVE,
            is_public=False,
        )
        Organization.objects.create(
            code="ORG-INACTIVE",
            name="Inactiva",
            status=Organization.Status.INACTIVE,
            is_public=True,
        )
        Organization.objects.create(
            code="ORG-DELETED",
            name="Eliminada",
            status=Organization.Status.DELETED,
            is_public=True,
        )

        response = self.client.get(reverse("organization_list"))

        self.assertContains(response, visible.name)
        self.assertNotContains(response, "Privada")
        self.assertNotContains(response, "Inactiva")
        self.assertNotContains(response, "Eliminada")

    def test_staff_list_can_see_inactive_and_private_but_not_deleted(self):
        self.client.force_login(self.staff_user)
        Organization.objects.create(
            code="ORG-ACTIVE",
            name="Activa",
            status=Organization.Status.ACTIVE,
            is_public=True,
        )
        Organization.objects.create(
            code="ORG-PRIVATE",
            name="Privada",
            status=Organization.Status.ACTIVE,
            is_public=False,
        )
        Organization.objects.create(
            code="ORG-INACTIVE",
            name="Inactiva",
            status=Organization.Status.INACTIVE,
            is_public=True,
        )
        Organization.objects.create(
            code="ORG-DELETED",
            name="Eliminada",
            status=Organization.Status.DELETED,
            is_public=True,
        )

        response = self.client.get(reverse("organization_list"))

        self.assertContains(response, "Activa")
        self.assertContains(response, "Privada")
        self.assertContains(response, "Inactiva")
        self.assertNotContains(response, "Eliminada")

    def test_anonymous_can_view_public_active_organization_detail(self):
        organization = Organization.objects.create(
            code="ORG-DETAIL",
            name="Detalle publico",
            status=Organization.Status.ACTIVE,
            is_public=True,
        )

        response = self.client.get(
            reverse("organization_details", kwargs={"code": organization.code})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, organization.name)

    def test_anonymous_cannot_view_private_organization_detail(self):
        organization = Organization.objects.create(
            code="ORG-PRIVATE-DETAIL",
            name="Detalle privado",
            status=Organization.Status.ACTIVE,
            is_public=False,
        )

        response = self.client.get(
            reverse("organization_details", kwargs={"code": organization.code})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Acceso denegado")
        self.assertNotContains(response, organization.name)

    def test_deleted_organization_detail_is_not_rendered_as_normal_detail(self):
        organization = Organization.objects.create(
            code="ORG-DELETED-DETAIL",
            name="Detalle eliminado",
            status=Organization.Status.DELETED,
            is_public=True,
        )

        response = self.client.get(
            reverse("organization_details", kwargs={"code": organization.code})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Acceso denegado")
        self.assertNotContains(response, organization.name)

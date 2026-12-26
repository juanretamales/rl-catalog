from django.test import TestCase
from django.urls import reverse

from core.models import Organization, User


class PanelOrganizationCrudTests(TestCase):
    """
    CRUD esperado para Organization desde el panel.

    Reglas esperadas:
    - Staff puede crear y actualizar organizaciones.
    - Staff no superuser elimina logicamente con status=DELETED.
    - Admin/superuser puede eliminar fisicamente desde panel.
    """

    def setUp(self):
        self.staff_user = User.objects.create_user(
            username="moderator",
            password="pass",
            is_staff=True,
            is_superuser=False,
        )
        self.admin_user = User.objects.create_superuser(
            username="admin",
            password="pass",
        )

    def test_staff_can_create_organization_with_lifecycle_fields(self):
        self.client.force_login(self.staff_user)
        parent = Organization.objects.create(
            code="ORG-PARENT",
            name="Organizacion Padre",
        )

        response = self.client.post(
            reverse("panel_organization_create"),
            {
                "code": "ORG-TEST",
                "name": "Organizacion Test",
                "description": "Descripcion de prueba",
                "parent": str(parent.id),
                "level": "2",
                "status": Organization.Status.INACTIVE,
                "is_public": "on",
                "sort_order": "7",
            },
        )

        self.assertEqual(response.status_code, 302)
        organization = Organization.objects.get(code="ORG-TEST")
        self.assertEqual(organization.name, "Organizacion Test")
        self.assertEqual(organization.description, "Descripcion de prueba")
        self.assertEqual(organization.parent, parent)
        self.assertEqual(organization.level, 2)
        self.assertEqual(organization.status, Organization.Status.INACTIVE)
        self.assertTrue(organization.is_public)
        self.assertEqual(organization.sort_order, 7)

    def test_staff_cannot_create_organization_with_duplicate_code(self):
        self.client.force_login(self.staff_user)
        Organization.objects.create(code="ORG-DUP", name="Original")

        response = self.client.post(
            reverse("panel_organization_create"),
            {
                "code": "ORG-DUP",
                "name": "Duplicada",
                "description": "No debe crearse",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Organization.objects.filter(code="ORG-DUP").count(), 1)

    def test_staff_can_update_organization_with_lifecycle_fields(self):
        self.client.force_login(self.staff_user)
        parent = Organization.objects.create(code="ORG-PARENT", name="Padre")
        organization = Organization.objects.create(
            code="ORG-EDIT",
            name="Antes",
            status=Organization.Status.ACTIVE,
            is_public=True,
        )

        response = self.client.post(
            reverse("panel_organization_edit", kwargs={"org_id": organization.id}),
            {
                "code": "ORG-EDIT-UPDATED",
                "name": "Despues",
                "description": "Actualizada",
                "parent": str(parent.id),
                "level": "3",
                "status": Organization.Status.INACTIVE,
                "is_public": "",
                "sort_order": "11",
            },
        )

        self.assertEqual(response.status_code, 302)
        organization.refresh_from_db()
        self.assertEqual(organization.code, "ORG-EDIT-UPDATED")
        self.assertEqual(organization.name, "Despues")
        self.assertEqual(organization.description, "Actualizada")
        self.assertEqual(organization.parent, parent)
        self.assertEqual(organization.level, 3)
        self.assertEqual(organization.status, Organization.Status.INACTIVE)
        self.assertFalse(organization.is_public)
        self.assertEqual(organization.sort_order, 11)

    def test_staff_delete_marks_organization_as_deleted(self):
        self.client.force_login(self.staff_user)
        organization = Organization.objects.create(
            code="ORG-SOFT-DELETE",
            name="Soft delete",
            status=Organization.Status.ACTIVE,
        )

        response = self.client.post(
            reverse("panel_organization_delete", kwargs={"org_id": organization.id})
        )

        self.assertEqual(response.status_code, 302)
        organization.refresh_from_db()
        self.assertEqual(organization.status, Organization.Status.DELETED)

    def test_admin_delete_removes_organization_from_database(self):
        self.client.force_login(self.admin_user)
        organization = Organization.objects.create(
            code="ORG-HARD-DELETE",
            name="Hard delete",
        )

        response = self.client.post(
            reverse("panel_organization_delete", kwargs={"org_id": organization.id})
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(Organization.objects.filter(id=organization.id).exists())

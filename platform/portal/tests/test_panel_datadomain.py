from django.test import TestCase
from django.urls import reverse

from core.models import DataDomain, User


class PanelDataDomainCrudTests(TestCase):
    """
    CRUD esperado para DataDomain desde el panel.

    Reglas esperadas:
    - Staff puede crear y actualizar dominios.
    - Staff no superuser elimina logicamente con status=DELETED.
    - Admin/superuser puede eliminar fisicamente desde panel.
    """

    def setUp(self):
        self.staff_user = User.objects.create_user(
            username="domain_moderator",
            password="pass",
            is_staff=True,
            is_superuser=False,
        )
        self.admin_user = User.objects.create_superuser(
            username="domain_admin",
            password="pass",
        )

    def test_staff_can_create_datadomain_with_lifecycle_fields(self):
        self.client.force_login(self.staff_user)
        parent = DataDomain.objects.create(
            code="DOM-PARENT",
            name="Dominio Padre",
        )

        response = self.client.post(
            reverse("panel_datadomain_create"),
            {
                "code": "DOM-TEST",
                "name": "Dominio Test",
                "description": "Descripcion de dominio",
                "icon": "bi-database",
                "parent": str(parent.id),
                "status": DataDomain.Status.INACTIVE,
                "is_public": "on",
                "sort_order": "5",
            },
        )

        self.assertEqual(response.status_code, 302)
        domain = DataDomain.objects.get(code="DOM-TEST")
        self.assertEqual(domain.name, "Dominio Test")
        self.assertEqual(domain.description, "Descripcion de dominio")
        self.assertEqual(domain.icon, "bi-database")
        self.assertEqual(domain.parent, parent)
        self.assertEqual(domain.status, DataDomain.Status.INACTIVE)
        self.assertTrue(domain.is_public)
        self.assertEqual(domain.sort_order, 5)

    def test_staff_cannot_create_datadomain_with_duplicate_code(self):
        self.client.force_login(self.staff_user)
        DataDomain.objects.create(code="DOM-DUP", name="Original")

        response = self.client.post(
            reverse("panel_datadomain_create"),
            {
                "code": "DOM-DUP",
                "name": "Duplicado",
                "description": "No debe crearse",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(DataDomain.objects.filter(code="DOM-DUP").count(), 1)

    def test_staff_can_update_datadomain_with_lifecycle_fields(self):
        self.client.force_login(self.staff_user)
        parent = DataDomain.objects.create(code="DOM-PARENT", name="Padre")
        domain = DataDomain.objects.create(
            code="DOM-EDIT",
            name="Antes",
            status=DataDomain.Status.ACTIVE,
            is_public=True,
        )

        response = self.client.post(
            reverse("panel_datadomain_edit", kwargs={"domain_id": domain.id}),
            {
                "code": "DOM-EDIT-UPDATED",
                "name": "Despues",
                "description": "Actualizado",
                "icon": "bi-collection",
                "parent": str(parent.id),
                "status": DataDomain.Status.INACTIVE,
                "is_public": "",
                "sort_order": "9",
            },
        )

        self.assertEqual(response.status_code, 302)
        domain.refresh_from_db()
        self.assertEqual(domain.code, "DOM-EDIT-UPDATED")
        self.assertEqual(domain.name, "Despues")
        self.assertEqual(domain.description, "Actualizado")
        self.assertEqual(domain.icon, "bi-collection")
        self.assertEqual(domain.parent, parent)
        self.assertEqual(domain.status, DataDomain.Status.INACTIVE)
        self.assertFalse(domain.is_public)
        self.assertEqual(domain.sort_order, 9)

    def test_staff_delete_marks_datadomain_as_deleted(self):
        self.client.force_login(self.staff_user)
        domain = DataDomain.objects.create(
            code="DOM-SOFT-DELETE",
            name="Soft delete",
            status=DataDomain.Status.ACTIVE,
        )

        response = self.client.post(
            reverse("panel_datadomain_delete", kwargs={"domain_id": domain.id})
        )

        self.assertEqual(response.status_code, 302)
        domain.refresh_from_db()
        self.assertEqual(domain.status, DataDomain.Status.DELETED)

    def test_admin_delete_removes_datadomain_from_database(self):
        self.client.force_login(self.admin_user)
        domain = DataDomain.objects.create(
            code="DOM-HARD-DELETE",
            name="Hard delete",
        )

        response = self.client.post(
            reverse("panel_datadomain_delete", kwargs={"domain_id": domain.id})
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(DataDomain.objects.filter(id=domain.id).exists())

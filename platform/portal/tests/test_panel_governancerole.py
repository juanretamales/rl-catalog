from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from core.models import GovernanceRole

User = get_user_model()


class PanelGovernanceRoleTests(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user(
            username="admin", password="password", is_staff=True
        )
        self.normal_user = User.objects.create_user(
            username="normal", password="password", is_staff=False
        )
        self.role = GovernanceRole.objects.create(
            name="Data Owner", code="DATA_OWNER", description="Owns the data"
        )

    def test_panel_governancerole_list_requires_staff(self):
        url = reverse("panel_governanceroles")
        self.client.force_login(self.normal_user)
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 200)

    def test_panel_governancerole_list_shows_items(self):
        url = reverse("panel_governanceroles")
        self.client.force_login(self.staff_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Data Owner")

    def test_panel_governancerole_create_valid(self):
        url = reverse("panel_governancerole_create")
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "name": "Data Steward",
            "code": "DATA_STEWARD",
            "description": "Stewards the data",
        })
        if response.status_code != 302:
            print("CREATE ERRORS:", response.context.get("form", None) and response.context["form"].errors)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(GovernanceRole.objects.filter(code="DATA_STEWARD").exists())

    def test_panel_governancerole_edit_valid(self):
        url = reverse("panel_governancerole_edit", kwargs={"role_id": self.role.id})
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "name": "Data Owner Updated",
            "code": self.role.code,
            "description": self.role.description,
        })
        if response.status_code != 302:
            print("EDIT ERRORS:", response.context.get("form", None) and response.context["form"].errors)
        self.assertEqual(response.status_code, 302)
        self.role.refresh_from_db()
        self.assertEqual(self.role.name, "Data Owner Updated")

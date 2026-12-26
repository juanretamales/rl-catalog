from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from core.models import VisibilityLevel

User = get_user_model()


class PanelVisibilityLevelTests(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user(
            username="admin", password="password", is_staff=True
        )
        self.normal_user = User.objects.create_user(
            username="normal", password="password", is_staff=False
        )
        self.vl = VisibilityLevel.objects.create(
            code="PUB", name="Public", description="Public Data"
        )

    def test_panel_visibilitylevel_list_requires_staff(self):
        url = reverse("panel_visibilitylevels")
        self.client.force_login(self.normal_user)
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 200)

    def test_panel_visibilitylevel_list_shows_items(self):
        url = reverse("panel_visibilitylevels")
        self.client.force_login(self.staff_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Public")

    def test_panel_visibilitylevel_create_valid(self):
        url = reverse("panel_visibilitylevel_create")
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "code": "RES",
            "name": "Restricted",
            "description": "Restricted Data",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(VisibilityLevel.objects.filter(code="RES").exists())

    def test_panel_visibilitylevel_edit_valid(self):
        url = reverse("panel_visibilitylevel_edit", kwargs={"vl_id": self.vl.id})
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "code": self.vl.code,
            "name": "Public Updated",
            "description": self.vl.description,
        })
        self.assertEqual(response.status_code, 302)
        self.vl.refresh_from_db()
        self.assertEqual(self.vl.name, "Public Updated")

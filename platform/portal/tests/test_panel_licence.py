from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from core.models import Licence

User = get_user_model()


class PanelLicenceTests(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user(
            username="admin", password="password", is_staff=True
        )
        self.normal_user = User.objects.create_user(
            username="normal", password="password", is_staff=False
        )
        self.licence = Licence.objects.create(
            name="CC0", code="CC0", description="Public Domain"
        )

    def test_panel_licence_list_requires_staff(self):
        url = reverse("panel_licences")
        self.client.force_login(self.normal_user)
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 200)

    def test_panel_licence_list_shows_items(self):
        url = reverse("panel_licences")
        self.client.force_login(self.staff_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "CC0")

    def test_panel_licence_create_valid(self):
        url = reverse("panel_licence_create")
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "name": "CC-BY",
            "code": "CC_BY",
            "description": "Attribution",
            "url": "http://example.com/cc-by",
        })
        if response.status_code != 302:
            print("CREATE ERRORS:", response.context.get("form", None) and response.context["form"].errors)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Licence.objects.filter(code="CC_BY").exists())

    def test_panel_licence_edit_valid(self):
        url = reverse("panel_licence_edit", kwargs={"licence_id": self.licence.id})
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "name": "CC0 Updated",
            "code": self.licence.code,
            "description": self.licence.description,
            "url": "http://example.com/cc0",
        })
        if response.status_code != 302:
            print("EDIT ERRORS:", response.context.get("form", None) and response.context["form"].errors)
        self.assertEqual(response.status_code, 302)
        self.licence.refresh_from_db()
        self.assertEqual(self.licence.name, "CC0 Updated")

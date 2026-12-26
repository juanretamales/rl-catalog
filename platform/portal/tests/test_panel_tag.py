from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from core.models import Tag

User = get_user_model()


class PanelTagTests(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user(
            username="admin", password="password", is_staff=True
        )
        self.normal_user = User.objects.create_user(
            username="normal", password="password", is_staff=False
        )
        self.tag = Tag.objects.create(
            name="ETL", description="ETL Processes", metadata={}
        )

    def test_panel_tag_list_requires_staff(self):
        url = reverse("panel_tags")
        self.client.force_login(self.normal_user)
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 200)

    def test_panel_tag_list_shows_items(self):
        url = reverse("panel_tags")
        self.client.force_login(self.staff_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ETL")

    def test_panel_tag_create_valid(self):
        url = reverse("panel_tag_create")
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "name": "CRM",
            "description": "CRM System",
            "metadata": "{}",
        })
        if response.status_code != 302:
            print("CREATE ERRORS:", response.context.get("form", None) and response.context["form"].errors)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Tag.objects.filter(name="CRM").exists())

    def test_panel_tag_edit_valid(self):
        url = reverse("panel_tag_edit", kwargs={"tag_id": self.tag.id})
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "name": "ETL Updated",
            "description": self.tag.description,
            "metadata": "{}",
        })
        if response.status_code != 302:
            print("EDIT ERRORS:", response.context.get("form", None) and response.context["form"].errors)
        self.assertEqual(response.status_code, 302)
        self.tag.refresh_from_db()
        self.assertEqual(self.tag.name, "ETL Updated")

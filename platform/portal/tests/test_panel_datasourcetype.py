from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from core.models import DataSourceType

User = get_user_model()


class PanelDataSourceTypeTests(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user(
            username="admin", password="password", is_staff=True
        )
        self.normal_user = User.objects.create_user(
            username="normal", password="password", is_staff=False
        )
        self.dst = DataSourceType.objects.create(
            name="Database", code="DATABASE", description="DB"
        )

    def test_panel_datasourcetype_list_requires_staff(self):
        url = reverse("panel_datasourcetypes")
        self.client.force_login(self.normal_user)
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 200)

    def test_panel_datasourcetype_list_shows_items(self):
        url = reverse("panel_datasourcetypes")
        self.client.force_login(self.staff_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Database")

    def test_panel_datasourcetype_create_valid(self):
        url = reverse("panel_datasourcetype_create")
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "name": "API Endpoint",
            "code": "API_ENDPOINT",
            "sort_order": 0,
            "is_active": True,
        })
        if response.status_code != 302:
            print("CREATE ERRORS:", response.context["form"].errors)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(DataSourceType.objects.filter(code="API_ENDPOINT").exists())

    def test_panel_datasourcetype_edit_valid(self):
        url = reverse("panel_datasourcetype_edit", kwargs={"dst_id": self.dst.id})
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "name": "Database Updated",
            "code": self.dst.code,
            "sort_order": 0,
            "is_active": True,
        })
        if response.status_code != 302:
            print("EDIT ERRORS:", response.context["form"].errors)
        self.assertEqual(response.status_code, 302)
        self.dst.refresh_from_db()
        self.assertEqual(self.dst.name, "Database Updated")

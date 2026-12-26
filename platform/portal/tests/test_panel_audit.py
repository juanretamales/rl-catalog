from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone

from core.models import (
    DataSource,
    DataSourceType,
    DataSourceAccessEvent,
    DataSourcePermissionGrant,
    DataSourcePermissionEvent,
    VisibilityLevel
)

User = get_user_model()

class PanelAuditTests(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user(
            username="admin", password="password", is_staff=True
        )
        self.normal_user = User.objects.create_user(
            username="normal", password="password", is_staff=False
        )
        
        self.dst = DataSourceType.objects.create(
            code="TEST", name="Test Type", sort_order=10
        )
        
        self.vl = VisibilityLevel.objects.create(
            code="PUB", name="Public"
        )

        self.ds = DataSource.objects.create(
            code="DS1",
            name="Test DS",
            data_source_type=self.dst,
            visibility_level=self.vl,
            created_by=self.staff_user
        )

        # Access event
        self.access_event = DataSourceAccessEvent.objects.create(
            datasource=self.ds,
            user=self.normal_user,
            action=DataSourceAccessEvent.Action.VIEW,
            result=DataSourceAccessEvent.Result.SUCCESS
        )

        # Permission Grant -> Permission Event
        self.grant = DataSourcePermissionGrant.objects.create(
            datasource=self.ds,
            subject_user=self.normal_user,
            permission=DataSourcePermissionGrant.Permission.READ,
            status=DataSourcePermissionGrant.Status.ACTIVE,
            valid_from=timezone.now()
        )
        
        self.permission_event = DataSourcePermissionEvent.objects.create(
            grant=self.grant,
            event_type=DataSourcePermissionEvent.EventType.GRANT,
            actor=self.staff_user
        )

    def test_panel_audit_access_list_requires_staff(self):
        url = reverse("panel_audit_access")
        self.client.force_login(self.normal_user)
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 200)

    def test_panel_audit_access_list_shows_items(self):
        url = reverse("panel_audit_access")
        self.client.force_login(self.staff_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.ds.name)
        self.assertContains(response, self.normal_user.username)
        self.assertContains(response, "Visualización")

    def test_panel_audit_permissions_list_requires_staff(self):
        url = reverse("panel_audit_permissions")
        self.client.force_login(self.normal_user)
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 200)

    def test_panel_audit_permissions_list_shows_items(self):
        url = reverse("panel_audit_permissions")
        self.client.force_login(self.staff_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.ds.name)
        self.assertContains(response, self.normal_user.username)
        self.assertContains(response, "Otorgado")

from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from api.tests.base import APITestMixin
from core.models import (
    DataSource, 
    DataSourceType, 
    DataSourceAccessEvent, 
    DataSourcePermissionEvent,
    DataSourcePermissionGrant
)
from django.utils import timezone

class TestApiAuditEvents(APITestMixin, APITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.ds_type = DataSourceType.objects.create(name="PostgreSQL", code="postgres")
        cls.datasource = DataSource.objects.create(
            name="Test Audit DataSource",
            code="test-audit-ds",
            data_source_type=cls.ds_type,
            status="PUBLISHED",
            created_by=cls.admin
        )
        
    def test_datasource_retrieve_creates_access_event(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("datasources-detail", args=[self.datasource.id])
        
        initial_events = DataSourceAccessEvent.objects.filter(datasource=self.datasource).count()
        
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        final_events = DataSourceAccessEvent.objects.filter(datasource=self.datasource).count()
        self.assertEqual(final_events, initial_events + 1)
        
        event = DataSourceAccessEvent.objects.filter(datasource=self.datasource).last()
        self.assertEqual(event.action, DataSourceAccessEvent.Action.API_CALL)
        self.assertEqual(event.result, DataSourceAccessEvent.Result.SUCCESS)
        self.assertEqual(event.user, self.admin)

    def test_permission_grant_creates_permission_event(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("datasourcepermissiongrants-list")
        
        data = {
            "datasource": self.datasource.id,
            "subject_user": self.user.id,
            "permission": "READ",
            "status": "ACTIVE",
            "valid_from": timezone.now().date(),
            "reason": "Test grant"
        }
        
        initial_events = DataSourcePermissionEvent.objects.count()
        
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        final_events = DataSourcePermissionEvent.objects.count()
        self.assertEqual(final_events, initial_events + 1)
        
        event = DataSourcePermissionEvent.objects.last()
        self.assertEqual(event.event_type, DataSourcePermissionEvent.EventType.GRANT)
        self.assertEqual(event.actor, self.admin)
        self.assertEqual(event.grant.id, response.data["id"])

    def test_permission_revoke_creates_permission_event(self):
        # Create grant first
        grant = DataSourcePermissionGrant.objects.create(
            datasource=self.datasource,
            subject_user=self.user,
            permission="READ",
            status="ACTIVE",
            granted_by=self.admin,
            granted_at=timezone.now()
        )
        
        self.client.force_authenticate(user=self.admin)
        url = reverse("datasourcepermissiongrants-detail", args=[grant.id])
        
        initial_events = DataSourcePermissionEvent.objects.filter(grant=grant).count()
        
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        
        final_events = DataSourcePermissionEvent.objects.filter(grant=grant).count()
        self.assertEqual(final_events, initial_events + 1)
        
        event = DataSourcePermissionEvent.objects.filter(grant=grant).last()
        self.assertEqual(event.event_type, DataSourcePermissionEvent.EventType.REVOKE)
        self.assertEqual(event.actor, self.admin)
        
        grant.refresh_from_db()
        self.assertEqual(grant.status, "REVOKED")

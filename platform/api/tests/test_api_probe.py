import unittest.mock as mock
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from api.tests.base import APITestMixin
from core.models import (
    DataSource, 
    DataSourceType, 
    RLProbeNode, 
    DataSourceProbeLink,
    DataSourceProbeUser
)

class TestApiProbe(APITestMixin, APITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.ds_type = DataSourceType.objects.create(name="PostgreSQL", code="postgres")
        cls.datasource = DataSource.objects.create(
            name="Probe DataSource",
            code="probe-ds",
            data_source_type=cls.ds_type,
            status="PUBLISHED",
            created_by=cls.admin
        )
        cls.probe_node = RLProbeNode.objects.create(
            name="Local Probe",
            code="local-probe",
            base_url="http://localhost:8080",
            probe_id="local-probe-id",
            key_id="local-key-id",
            status="ACTIVE",
            created_by=cls.admin
        )

    def test_probe_node_crud(self):
        self.client.force_authenticate(user=self.admin)
        
        # Test Retrieve
        url = reverse("rlprobenodes-detail", args=[self.probe_node.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.json()
        self.assertEqual(data["code"], "local-probe")
        self.assertEqual(data["probe_id"], "local-probe-id")
        self.assertEqual(data["key_id"], "local-key-id")
        
        # Test Create
        url_list = reverse("rlprobenodes-list")
        create_data = {
            "name": "New Probe",
            "code": "new-probe",
            "base_url": "http://example.com",
            "probe_id": "new-probe-id",
            "key_id": "new-key-id",
            "status": "ACTIVE"
        }
        create_response = self.client.post(url_list, create_data, format="json")
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        
        # Verify it was saved in DB
        node = RLProbeNode.objects.get(code="new-probe")
        self.assertEqual(node.probe_id, "new-probe-id")

    def test_probe_link_creation(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("datasourceprobelinks-list")
        
        data = {
            "datasource": self.datasource.id,
            "probe_node": self.probe_node.id,
            "probe_target": "db_main",
            "is_health_check_enabled": True
        }
        
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DataSourceProbeLink.objects.count(), 1)
        
        link = DataSourceProbeLink.objects.first()
        self.assertEqual(link.probe_target, "db_main")

    @mock.patch("api.viewsets.probe_viewsets.ProbeClient")
    def test_probe_user_sync_success(self, MockProbeClient):
        # Create a ProbeLink
        DataSourceProbeLink.objects.create(
            datasource=self.datasource,
            probe_node=self.probe_node,
            probe_target="db_main",
            is_health_check_enabled=True
        )
        
        # Setup Mock
        mock_instance = MockProbeClient.return_value
        mock_instance.query.return_value = {
            "users": [
                {"username": "admin"}, # Might be matched if there is a local 'admin' user
                {"username": "unknown_dev"}
            ]
        }
        
        self.client.force_authenticate(user=self.admin)
        url = reverse("datasourceprobeusers-sync")
        
        response = self.client.post(url, {"datasource_code": self.datasource.code}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.json()
        self.assertEqual(data["new_users_added"], 2)
        
        # Verify in DB
        users = DataSourceProbeUser.objects.filter(datasource=self.datasource)
        self.assertEqual(users.count(), 2)
        usernames = [u.probe_username for u in users]
        self.assertIn("admin", usernames)
        self.assertIn("unknown_dev", usernames)
        
        # Check mapping logic (admin is likely mapped to self.admin)
        admin_probe_user = users.get(probe_username="admin")
        self.assertEqual(admin_probe_user.user, self.admin)

    def test_probe_user_sync_no_link(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("datasourceprobeusers-sync")
        
        response = self.client.post(url, {"datasource_code": self.datasource.code}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.json()["error"], "DataSource no está enlazado a ningún Probe.")

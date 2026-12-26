from rest_framework.test import APITestCase
from .base import APITestMixin

class TestArtifact(APITestMixin, APITestCase):
    def test_list_access(self):
        # Unauthenticated should be denied
        response = self.client.get(self.get_endpoint('artifacts'))
        self.assertEqual(response.status_code, 401)

        # Authenticated regular user can list
        client = self.auth_client(self.user)
        response = client.get(self.get_endpoint('artifacts'))
        self.assertEqual(response.status_code, 200)

        # Staff can list
        client = self.auth_client(self.staff)
        response = client.get(self.get_endpoint('artifacts'))
        self.assertEqual(response.status_code, 200)

        # Admin can list
        client = self.auth_client(self.admin)
        response = client.get(self.get_endpoint('artifacts'))
        self.assertEqual(response.status_code, 200)

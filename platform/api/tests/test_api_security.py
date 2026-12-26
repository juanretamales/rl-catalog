from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

class ApiSecurityTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_api_endpoints_require_authentication(self):
        """
        Verify that core API endpoints reject unauthenticated requests.
        """
        endpoints = [
            reverse("datasources-list"),
            reverse("datasourceattachments-list"),
            reverse("datasourcepermissiongrants-list"),
            reverse("datasourcerelations-list"),
            reverse("datasourceaccessevents-list"),
        ]
        
        for url in endpoints:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 401, f"Endpoint {url} did not return 401 for anonymous user.")

    def test_global_search_strips_nul_bytes(self):
        """
        Regression test (OWASP ZAP #100000): NUL bytes in ?q=%00 must not cause HTTP 500 on PostgreSQL.
        """
        url = reverse("global-search")
        resp_only_nul = self.client.get(f"{url}?q=%00")
        self.assertEqual(resp_only_nul.status_code, 400)

        resp_mixed_nul = self.client.get(f"{url}?q=test%00")
        self.assertEqual(resp_mixed_nul.status_code, 200)

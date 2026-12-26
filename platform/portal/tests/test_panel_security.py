from django.test import TestCase, Client
from django.urls import reverse
from core.models import User


class PanelSecurityTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.regular_user = User.objects.create_user(
            username="sec_regular",
            email="sec_reg@rl.local",
            password="Password123!",
            is_staff=False,
            is_superuser=False,
            login_habilitado=True,
        )

    def test_panel_views_require_authentication_and_staff(self):
        """Panel endpoints must redirect anonymous and non-staff users (never 200 OK)."""
        endpoints = [
            reverse("panel_home"),
            reverse("panel_datasources"),
            reverse("panel_datadomains"),
            reverse("panel_organizations"),
            reverse("panel_users"),
            reverse("panel_probenodes"),
            reverse("panel_artifacts"),
        ]
        allowed_prefixes = ("/", "/login/", "/accounts/login/")

        for url in endpoints:
            with self.subTest(actor="anonymous", url=url):
                response = self.client.get(url)
                self.assertEqual(
                    response.status_code,
                    302,
                    f"Anonymous user got {response.status_code} on {url}; expected 302 redirect.",
                )
                self.assertTrue(
                    response.url == "/" or response.url.startswith(allowed_prefixes[1:]),
                    f"Unexpected redirect target {response.url} for {url}",
                )

        self.client.force_login(self.regular_user)
        for url in endpoints:
            with self.subTest(actor="regular_user", url=url):
                response = self.client.get(url)
                self.assertEqual(
                    response.status_code,
                    302,
                    f"Non-staff user got {response.status_code} on {url}; expected 302 redirect.",
                )

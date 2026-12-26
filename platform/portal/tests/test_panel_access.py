from django.test import TestCase
from django.urls import reverse

from core.models import User


class PanelAccessTests(TestCase):
    """
    Pruebas de acceso al panel.

    El panel es una interfaz administrativa contextual del catalogo. No deberia
    quedar disponible para usuarios anonimos ni usuarios autenticados sin rol
    administrativo.
    """

    def setUp(self):
        self.regular_user = User.objects.create_user(
            username="regular",
            password="pass",
            is_staff=False,
        )

    def test_anonymous_user_cannot_access_panel_organization_list(self):
        response = self.client.get(reverse("panel_organizations"))

        self.assertNotEqual(response.status_code, 200)

    def test_regular_user_cannot_access_panel_organization_list(self):
        self.client.force_login(self.regular_user)

        response = self.client.get(reverse("panel_organizations"))

        self.assertNotEqual(response.status_code, 200)

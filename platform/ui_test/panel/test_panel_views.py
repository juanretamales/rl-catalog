from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()

class PanelViewsTestCase(TestCase):
    """
    ES: Tests para verificar que las vistas del Panel (Admin) funcionen correctamente
    y no se rompa su lógica al realizar cambios.
    EN: Tests to verify Panel views function properly.
    """
    
    def setUp(self):
        self.client = Client()
        # El panel requiere login y usualmente permisos de staff/admin
        self.admin_user = User.objects.create_superuser(
            username='admin_test', 
            password='password123',
            email='admin@test.com'
        )
        self.client.login(username='admin_test', password='password123')

    def test_panel_home_view(self):
        url = reverse('panel_home')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "El Home del Panel debería retornar 200 OK para administradores")

    def test_panel_datasource_list_view(self):
        url = reverse('panel_datasources')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "El listado de DataSources en Panel debería retornar 200 OK")

    def test_panel_organizations_view(self):
        url = reverse('panel_organizations')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "El listado de Organizaciones en Panel debería retornar 200 OK")

    def test_panel_datadomains_view(self):
        url = reverse('panel_datadomains')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "El listado de Dominios en Panel debería retornar 200 OK")

    def test_panel_users_view(self):
        url = reverse('panel_users')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "El listado de Usuarios en Panel debería retornar 200 OK")

    def test_panel_glossaries_view(self):
        url = reverse('panel_glossaries')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "El listado de Glosarios en Panel debería retornar 200 OK")

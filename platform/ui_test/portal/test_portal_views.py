from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()

class PortalViewsTestCase(TestCase):
    """
    ES: Tests para verificar que las vistas públicas del Portal funcionen correctamente
    y no se rompa su lógica al realizar cambios.
    EN: Tests to verify public Portal views function properly.
    """
    
    def setUp(self):
        self.client = Client()
        # Creamos un usuario de prueba (opcional para vistas públicas, pero útil)
        self.user = User.objects.create_user(username='test_user', password='password123')

    def test_home_view(self):
        url = reverse('inicio')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "El Home (inicio) debería retornar 200 OK")

    def test_datasource_list_view(self):
        url = reverse('datasource_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "El listado de DataSources debería retornar 200 OK")

    def test_organizations_view(self):
        url = reverse('organization_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "El listado de Organizaciones debería retornar 200 OK")

    def test_datadomains_view(self):
        url = reverse('datadomain_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "El listado de Dominios de Datos debería retornar 200 OK")

    def test_login_view(self):
        url = reverse('login')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "La vista de Login debería retornar 200 OK")

    def test_concepts_view(self):
        url = reverse('site_concepts')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "La vista de Conceptos debería retornar 200 OK")

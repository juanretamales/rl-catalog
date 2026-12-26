from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from core.models import Glossary, GlossaryTerm

User = get_user_model()


class PanelGlossaryTests(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user(
            username="admin", password="password", is_staff=True
        )
        self.normal_user = User.objects.create_user(
            username="normal", password="password", is_staff=False
        )
        self.glossary = Glossary.objects.create(
            name="Glosario Electoral", code="GLOS_ELEC", status=Glossary.Status.DRAFT
        )

    def test_panel_glossary_list_requires_staff(self):
        url = reverse("panel_glossaries")
        self.client.force_login(self.normal_user)
        response = self.client.get(url)
        # Should be forbidden or redirect
        self.assertNotEqual(response.status_code, 200)

    def test_panel_glossary_list_shows_glossaries(self):
        url = reverse("panel_glossaries")
        self.client.force_login(self.staff_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Glosario Electoral")

    def test_panel_glossary_create_valid(self):
        url = reverse("panel_glossary_create")
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "name": "Nuevo Glosario",
            "code": "NUEVO_GLOS",
            "status": Glossary.Status.DRAFT,
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Glossary.objects.filter(code="NUEVO_GLOS").exists())

    def test_panel_glossary_edit_valid(self):
        url = reverse("panel_glossary_edit", kwargs={"glossary_id": self.glossary.id})
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "name": "Glosario Actualizado",
            "code": self.glossary.code,
            "status": self.glossary.status,
        })
        self.assertEqual(response.status_code, 302)
        self.glossary.refresh_from_db()
        self.assertEqual(self.glossary.name, "Glosario Actualizado")

    def test_panel_glossary_detail_shows_terms(self):
        GlossaryTerm.objects.create(
            glossary=self.glossary, name="Elector", definition="Definición"
        )
        url = reverse("panel_glossary_detail", kwargs={"glossary_id": self.glossary.id})
        self.client.force_login(self.staff_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Elector")

    def test_panel_glossaryterm_create_valid(self):
        url = reverse("panel_glossaryterm_create", kwargs={"glossary_id": self.glossary.id})
        self.client.force_login(self.staff_user)
        response = self.client.post(url, {
            "name": "Mesa de Votación",
            "definition": "Mesa donde votan.",
            "status": GlossaryTerm.Status.ACTIVE,
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(GlossaryTerm.objects.filter(name="Mesa de Votación", glossary=self.glossary).exists())

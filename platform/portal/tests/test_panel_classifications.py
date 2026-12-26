from django.test import TestCase, Client
from django.urls import reverse
from core.models import (
    Classification,
    ClassificationOption,
    DataSourceType,
    DataSource,
    DataSourceClassification,
)
from django.contrib.auth import get_user_model

User = get_user_model()

class PanelClassificationTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(username='admin', password='password')
        self.client.force_login(self.admin)
        
        self.ds_type = DataSourceType.objects.create(name="DB", code="db")
        self.datasource = DataSource.objects.create(
            name="Test DS", code="test-ds", status="PUBLISHED", data_source_type=self.ds_type, created_by=self.admin
        )
        
        self.classification = Classification.objects.create(
            name="Tags", is_multivalue=True, code="tags"
        )
        self.opt_tag1 = ClassificationOption.objects.create(
            classification=self.classification, name="Tag 1", code="tag1"
        )
        self.opt_tag2 = ClassificationOption.objects.create(
            classification=self.classification, name="Tag 2", code="tag2"
        )

    def test_panel_datasource_classifications_view(self):
        url = reverse("panel_datasource_classifications", args=[self.datasource.code])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Clasificaciones de Test DS")
        self.assertContains(response, "Agregar Clasificación")

    def test_panel_datasource_classification_add(self):
        url = reverse("panel_datasource_classification_add", args=[self.datasource.code])
        
        response = self.client.post(url, {
            "option": self.opt_tag1.pk
        })
        self.assertRedirects(response, reverse("panel_datasource_classifications", args=[self.datasource.code]))
        
        self.assertTrue(DataSourceClassification.objects.filter(datasource=self.datasource, option=self.opt_tag1).exists())
        
    def test_panel_datasource_classification_delete(self):
        assignment = DataSourceClassification.objects.create(
            datasource=self.datasource,
            option=self.opt_tag2,
            created_by=self.admin
        )
        url = reverse("panel_datasource_classification_delete", args=[self.datasource.code, assignment.pk])
        
        response = self.client.post(url)
        self.assertRedirects(response, reverse("panel_datasource_classifications", args=[self.datasource.code]))
        
        self.assertFalse(DataSourceClassification.objects.filter(pk=assignment.pk).exists())

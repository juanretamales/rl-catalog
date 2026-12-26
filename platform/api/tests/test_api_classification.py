from rest_framework.test import APITestCase
from rest_framework import status
from api.tests.base import APITestMixin
from core.models import (
    Classification,
    ClassificationOption,
    DataSourceType,
    DataSource,
    DataSourceStructure,
    DataSourceField,
    DataSourceClassification,
    DataSourceFieldClassification,
)

class ClassificationAPITestCase(APITestMixin, APITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.ds_type = DataSourceType.objects.create(name="DB", code="db")
        cls.datasource = DataSource.objects.create(
            name="Test DS", code="test-ds", status="PUBLISHED", data_source_type=cls.ds_type, created_by=cls.admin
        )
        cls.structure = DataSourceStructure.objects.create(
            datasource=cls.datasource, name="public", kind=DataSourceStructure.Kind.SCHEMA
        )
        cls.field = DataSourceField.objects.create(
            structure=cls.structure, name="email", data_type=DataSourceField.DataType.STRING
        )
        
        cls.classification_multivalue = Classification.objects.create(
            name="Tags", is_multivalue=True, code="tags"
        )
        cls.opt_tag1 = ClassificationOption.objects.create(
            classification=cls.classification_multivalue, name="Tag 1", code="tag1"
        )
        cls.opt_tag2 = ClassificationOption.objects.create(
            classification=cls.classification_multivalue, name="Tag 2", code="tag2"
        )
        
        cls.classification_single = Classification.objects.create(
            name="Madurez", is_multivalue=False, code="madurez"
        )
        cls.opt_draft = ClassificationOption.objects.create(
            classification=cls.classification_single, name="Draft", code="draft"
        )
        cls.opt_prod = ClassificationOption.objects.create(
            classification=cls.classification_single, name="Prod", code="prod"
        )

    def test_datasource_classification_multivalue(self):
        client = self.auth_client(self.admin)
        url = self.get_endpoint("datasourceclassifications")
        
        # Asignar Tag 1
        res1 = client.post(url, {
            "datasource": self.datasource.pk,
            "option": self.opt_tag1.pk
        })
        self.assertEqual(res1.status_code, status.HTTP_201_CREATED)
        
        # Asignar Tag 2 (válido porque is_multivalue=True)
        res2 = client.post(url, {
            "datasource": self.datasource.pk,
            "option": self.opt_tag2.pk
        })
        self.assertEqual(res2.status_code, status.HTTP_201_CREATED)

    def test_datasource_classification_singlevalue_validation(self):
        client = self.auth_client(self.admin)
        url = self.get_endpoint("datasourceclassifications")
        
        res1 = client.post(url, {
            "datasource": self.datasource.pk,
            "option": self.opt_draft.pk
        })
        self.assertEqual(res1.status_code, status.HTTP_201_CREATED)
        
        res2 = client.post(url, {
            "datasource": self.datasource.pk,
            "option": self.opt_prod.pk
        })
        self.assertEqual(res2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("option", res2.data)

    def test_field_classification_multivalue(self):
        client = self.auth_client(self.admin)
        url = self.get_endpoint("datasourcefieldclassifications")
        
        res1 = client.post(url, {
            "field": self.field.pk,
            "option": self.opt_tag1.pk
        })
        self.assertEqual(res1.status_code, status.HTTP_201_CREATED)
        
        res2 = client.post(url, {
            "field": self.field.pk,
            "option": self.opt_tag2.pk
        })
        self.assertEqual(res2.status_code, status.HTTP_201_CREATED)

    def test_field_classification_singlevalue_validation(self):
        client = self.auth_client(self.admin)
        url = self.get_endpoint("datasourcefieldclassifications")
        
        res1 = client.post(url, {
            "field": self.field.pk,
            "option": self.opt_draft.pk
        })
        self.assertEqual(res1.status_code, status.HTTP_201_CREATED)
        
        res2 = client.post(url, {
            "field": self.field.pk,
            "option": self.opt_prod.pk
        })
        self.assertEqual(res2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("option", res2.data)

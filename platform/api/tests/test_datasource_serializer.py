from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory
from core.models import DataSource, Organization, DataDomain, Tag, DataSourceType, DataSourceOrganization, DataSourceDomain
from api.serializers.datasource import DataSourceWriteSerializer

User = get_user_model()

class DataSourceWriteSerializerUpdateTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser")
        self.ds_type = DataSourceType.objects.create(code="TEST_TYPE", name="Test Type")
        
        self.datasource = DataSource.objects.create(
            code="DS1",
            name="Test DS",
            data_source_type=self.ds_type,
            created_by=self.user
        )
        
        self.org1 = Organization.objects.create(code="ORG1", name="Org 1")
        self.domain1 = DataDomain.objects.create(code="DOM1", name="Dom 1")
        self.tag1 = Tag.objects.create(name="tag1")
        
        DataSourceOrganization.objects.create(datasource=self.datasource, organization=self.org1)
        DataSourceDomain.objects.create(datasource=self.datasource, domain=self.domain1)
        self.datasource.tags.add(self.tag1)

        self.factory = APIRequestFactory()

    def get_serializer_context(self):
        request = self.factory.patch('/')
        request.user = self.user
        return {"request": request}

    def test_patch_relation_omitted(self):
        """PATCH con relación omitida: omitir organizations"""
        data = {"name": "Updated DS Name"}
        serializer = DataSourceWriteSerializer(
            instance=self.datasource, 
            data=data, 
            partial=True,
            context=self.get_serializer_context()
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        updated_ds = serializer.save()
        
        self.assertEqual(updated_ds.name, "Updated DS Name")
        # organizations was omitted, should be conserved
        self.assertEqual(updated_ds.organization_links.count(), 1)
        self.assertEqual(updated_ds.organization_links.first().organization, self.org1)

    def test_patch_empty_list(self):
        """PATCH con lista vacía: enviar organizations=[]"""
        data = {"organizations": []}
        serializer = DataSourceWriteSerializer(
            instance=self.datasource, 
            data=data, 
            partial=True,
            context=self.get_serializer_context()
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        updated_ds = serializer.save()
        
        # organizations was sent as [], should be cleared
        self.assertEqual(updated_ds.organization_links.count(), 0)

    def test_patch_domain_omitted(self):
        """PATCH con dominios omitidos: confirmar que se conservan"""
        data = {"name": "Updated DS Name"}
        serializer = DataSourceWriteSerializer(
            instance=self.datasource, 
            data=data, 
            partial=True,
            context=self.get_serializer_context()
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        updated_ds = serializer.save()
        
        # data_domains was omitted, should be conserved
        self.assertEqual(updated_ds.domain_links.count(), 1)
        self.assertEqual(updated_ds.domain_links.first().domain, self.domain1)

    def test_patch_tags_omitted(self):
        """PATCH con tags omitidos: confirmar que se conservan"""
        data = {"name": "Updated DS Name"}
        serializer = DataSourceWriteSerializer(
            instance=self.datasource, 
            data=data, 
            partial=True,
            context=self.get_serializer_context()
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        updated_ds = serializer.save()
        
        # tags was omitted, should be conserved
        self.assertEqual(updated_ds.tags.count(), 1)
        self.assertEqual(updated_ds.tags.first(), self.tag1)

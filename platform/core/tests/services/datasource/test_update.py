from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from core.models import DataSource, Organization, DataDomain, Tag, DataSourceType, DataSourceOrganization, DataSourceDomain
from core.services.datasource.update import UpdateDataSourceService, _NOT_PROVIDED

User = get_user_model()

class UpdateDataSourceServiceTest(TestCase):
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
        self.org2 = Organization.objects.create(code="ORG2", name="Org 2")
        self.domain1 = DataDomain.objects.create(code="DOM1", name="Dom 1")
        self.domain2 = DataDomain.objects.create(code="DOM2", name="Dom 2")
        self.tag1 = Tag.objects.create(name="tag1")
        self.tag2 = Tag.objects.create(name="tag2")
        
        # Setup inicial: ds1 con org1 y domain1
        DataSourceOrganization.objects.create(datasource=self.datasource, organization=self.org1)
        DataSourceDomain.objects.create(datasource=self.datasource, domain=self.domain1)
        self.datasource.tags.add(self.tag1)

    def test_update_base_fields(self):
        """Caso 1: Actualizar un campo base."""
        updated_ds = UpdateDataSourceService.execute(
            datasource=self.datasource,
            base_data={"name": "New Name DS"}
        )
        
        self.assertEqual(updated_ds.id, self.datasource.id)
        self.datasource.refresh_from_db()
        self.assertEqual(self.datasource.name, "New Name DS")

    def test_organization_omitted(self):
        """Caso 2: Organización omitida."""
        UpdateDataSourceService.execute(
            datasource=self.datasource,
            base_data={"name": "New Name DS"}
            # organizations no se pasa (_NOT_PROVIDED por defecto)
        )
        
        self.assertEqual(self.datasource.organization_links.count(), 1)
        self.assertEqual(self.datasource.organization_links.first().organization, self.org1)

    def test_organization_empty(self):
        """Caso 3: Organización vacía."""
        UpdateDataSourceService.execute(
            datasource=self.datasource,
            base_data={},
            organizations=[]
        )
        
        self.assertEqual(self.datasource.organization_links.count(), 0)

    def test_organizations_replaced(self):
        """Caso 4: Organizaciones reemplazadas."""
        UpdateDataSourceService.execute(
            datasource=self.datasource,
            base_data={},
            organizations=[self.org2]
        )
        
        self.assertEqual(self.datasource.organization_links.count(), 1)
        self.assertEqual(self.datasource.organization_links.first().organization, self.org2)

    def test_domain_omitted(self):
        """Caso 5: Dominio omitido."""
        UpdateDataSourceService.execute(
            datasource=self.datasource,
            base_data={}
            # data_domains no se pasa
        )
        
        self.assertEqual(self.datasource.domain_links.count(), 1)
        self.assertEqual(self.datasource.domain_links.first().domain, self.domain1)

    def test_domain_empty(self):
        """Caso 6: Dominio vacío."""
        UpdateDataSourceService.execute(
            datasource=self.datasource,
            base_data={},
            data_domains=[]
        )
        
        self.assertEqual(self.datasource.domain_links.count(), 0)

    def test_tags_omitted(self):
        """Caso 7: Tags omitidos."""
        UpdateDataSourceService.execute(
            datasource=self.datasource,
            base_data={}
            # tags no se pasa
        )
        
        self.assertEqual(self.datasource.tags.count(), 1)
        self.assertEqual(self.datasource.tags.first(), self.tag1)

    def test_tags_empty(self):
        """Caso 8: Tags vacíos."""
        UpdateDataSourceService.execute(
            datasource=self.datasource,
            base_data={},
            tags=[]
        )
        
        self.assertEqual(self.datasource.tags.count(), 0)

    def test_validation_and_rollback(self):
        """Caso 9: Validación y rollback."""
        # Un valor vacío en el name debe arrojar ValidationError de Django.
        # Capturamos el error y validamos rollback
        with self.assertRaises(ValidationError):
            UpdateDataSourceService.execute(
                datasource=self.datasource,
                base_data={"name": ""}, # name blank=False, null=False provocará ValidationError
                organizations=[self.org2] # Modificación de relaciones
            )
            
        self.datasource.refresh_from_db()
        # Verificar que el campo no cambió
        self.assertEqual(self.datasource.name, "Test DS")
        # Verificar que la relación tampoco cambió
        self.assertEqual(self.datasource.organization_links.count(), 1)
        self.assertEqual(self.datasource.organization_links.first().organization, self.org1)

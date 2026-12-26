from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from core.models import DataSource, VisibilityLevel, DataSourceType, DataSourceRelation

User = get_user_model()

class ApiRelationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        
        self.ds_type = DataSourceType.objects.create(
            code="DB", name="Database", is_active=True
        )
        
        self.vl_pub = VisibilityLevel.objects.create(code="PUB", name="Public")
        self.vl_res = VisibilityLevel.objects.create(code="RES", name="Restricted Selected")

        self.user_auth = User.objects.create_user(username="auth_user", password="password")
        self.user_staff = User.objects.create_superuser(username="staff_user", password="password", is_staff=True)

        self.ds_pub_1 = DataSource.objects.create(
            code="DS-PUB-1", name="DS Public 1", status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_pub, created_by=self.user_staff, data_source_type=self.ds_type
        )
        self.ds_pub_2 = DataSource.objects.create(
            code="DS-PUB-2", name="DS Public 2", status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_pub, created_by=self.user_staff, data_source_type=self.ds_type
        )
        self.ds_res = DataSource.objects.create(
            code="DS-RES", name="DS RES", status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_res, created_by=self.user_staff, data_source_type=self.ds_type
        )
        
        self.relation_pub_pub = DataSourceRelation.objects.create(
            from_datasource=self.ds_pub_1,
            to_datasource=self.ds_pub_2,
            relation_type=DataSourceRelation.RelationType.PRODUCES,
            label="Pub to Pub",
            created_by=self.user_staff
        )
        
        self.relation_pub_res = DataSourceRelation.objects.create(
            from_datasource=self.ds_pub_1,
            to_datasource=self.ds_res,
            relation_type=DataSourceRelation.RelationType.DEPENDS_ON,
            label="Pub to Res",
            created_by=self.user_staff
        )
        
        self.list_url = reverse("datasourcerelations-list")

    def test_api_relation_list_visibility(self):
        # 1. Normal user sees only pub_pub relation
        self.client.force_authenticate(user=self.user_auth)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        labels = [item.get("label") for item in results]
        
        self.assertIn("Pub to Pub", labels)
        self.assertNotIn("Pub to Res", labels)
        
        # 2. Staff user sees both relations
        self.client.force_authenticate(user=self.user_staff)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        labels = [item.get("label") for item in results]
        
        self.assertIn("Pub to Pub", labels)
        self.assertIn("Pub to Res", labels)

from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from core.models import DataSource, VisibilityLevel, DataSourceType, DataSourceAttachment, DataSourceAttachmentVersion

User = get_user_model()

class ApiVisibilityTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        
        # Create Data Source Type
        self.ds_type = DataSourceType.objects.create(
            code="DB", name="Database", is_active=True
        )
        
        # Create Visibility Levels
        self.vl_pub = VisibilityLevel.objects.create(code="PUB", name="Public")
        self.vl_int = VisibilityLevel.objects.create(code="INT", name="Internal")
        self.vl_ior = VisibilityLevel.objects.create(code="IOR", name="Internal Org")
        self.vl_rsi = VisibilityLevel.objects.create(code="RSI", name="Restricted Involved")
        self.vl_res = VisibilityLevel.objects.create(code="RES", name="Restricted Selected")

        # Create Users
        self.user_auth = User.objects.create_user(username="auth_user", password="password")
        self.user_staff = User.objects.create_superuser(username="staff_user", password="password", is_staff=True)

        # Create DataSources
        self.ds_pub = DataSource.objects.create(
            code="DS-PUB", name="DS Public", status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_pub, created_by=self.user_staff, data_source_type=self.ds_type
        )
        self.ds_int = DataSource.objects.create(
            code="DS-INT", name="DS Internal", status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_int, created_by=self.user_staff, data_source_type=self.ds_type
        )
        self.ds_ior = DataSource.objects.create(
            code="DS-IOR", name="DS IOR", status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_ior, created_by=self.user_staff, data_source_type=self.ds_type
        )
        self.ds_rsi = DataSource.objects.create(
            code="DS-RSI", name="DS RSI", status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_rsi, created_by=self.user_staff, data_source_type=self.ds_type
        )
        self.ds_res = DataSource.objects.create(
            code="DS-RES", name="DS RES", status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_res, created_by=self.user_staff, data_source_type=self.ds_type
        )
        
        self.att_pub = DataSourceAttachment.objects.create(datasource=self.ds_pub, created_by=self.user_staff)
        DataSourceAttachmentVersion.objects.create(attachment=self.att_pub, version_number=1, kind="url", external_url="http://pub.com", status="ACTIVE", created_by=self.user_staff)
        self.att_res = DataSourceAttachment.objects.create(datasource=self.ds_res, created_by=self.user_staff)
        DataSourceAttachmentVersion.objects.create(attachment=self.att_res, version_number=1, kind="url", external_url="http://res.com", status="ACTIVE", created_by=self.user_staff)
        
        self.list_url = reverse("datasources-list")
        self.pub_detail_url = reverse("datasources-detail", kwargs={"pk": self.ds_pub.pk})
        self.res_detail_url = reverse("datasources-detail", kwargs={"pk": self.ds_res.pk})

    def test_api_anon_user_sees_only_pub(self):
        response = self.client.get(self.list_url)
        # API requires auth, so anonymous should get 401
        self.assertEqual(response.status_code, 401)

    def test_api_auth_user_sees_pub_and_int(self):
        self.client.force_authenticate(user=self.user_auth)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        
        self.assertIn("DS-PUB", codes)
        self.assertIn("DS-INT", codes)
        self.assertNotIn("DS-RES", codes)

    def test_api_staff_user_sees_all(self):
        self.client.force_authenticate(user=self.user_staff)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        
        self.assertIn("DS-PUB", codes)
        self.assertIn("DS-INT", codes)
        self.assertIn("DS-RES", codes)

    def test_api_detail_view_returns_404_if_restricted(self):
        # Using authenticated user to bypass the 401 and test the 404
        self.client.force_authenticate(user=self.user_auth)
        response = self.client.get(self.res_detail_url)
        self.assertEqual(response.status_code, 404)
        
        response_pub = self.client.get(self.pub_detail_url)
        self.assertEqual(response_pub.status_code, 200)

    def test_api_nested_visibility(self):
        # Auth user should see pub attachment but not res attachment
        self.client.force_authenticate(user=self.user_auth)
        att_url = reverse("datasourceattachments-list")
        response = self.client.get(att_url)
        self.assertEqual(response.status_code, 200)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        
        urls = [item.get("external_url") for item in results]
        self.assertIn("http://pub.com", urls)
        self.assertNotIn("http://res.com", urls)
        
        # Staff user should see both
        self.client.force_authenticate(user=self.user_staff)
        response = self.client.get(att_url)
        self.assertEqual(response.status_code, 200)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        
        urls = [item.get("external_url") for item in results]
        self.assertIn("http://pub.com", urls)
        self.assertIn("http://res.com", urls)

    def test_api_ior_visibility_fail_closed(self):
        # Auth normal user
        self.client.force_authenticate(user=self.user_auth)
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertNotIn("DS-IOR", codes)
        
        # Staff user
        self.client.force_authenticate(user=self.user_staff)
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertIn("DS-IOR", codes)

    def test_api_ior_visibility_membership_logic(self):
        from core.models import OrganizationRole, UserOrganizationMembership, Organization, DataSourceOrganization
        from django.utils import timezone
        import datetime
        
        org = Organization.objects.create(code="ORG1", name="Organization 1", is_public=True)
        DataSourceOrganization.objects.create(datasource=self.ds_ior, organization=org)
        
        role = OrganizationRole.objects.create(code="MEMBER", name="Member", status="ACTIVE")
        
        # 1. Anon doesn't see IOR (gets 401, but logic is same)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 401)
        
        # 2. Auth without membership doesn't see IOR
        self.client.force_authenticate(user=self.user_auth)
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertNotIn("DS-IOR", codes)
        
        # 3. Auth with membership in non-associated org doesn't see IOR
        org2 = Organization.objects.create(code="ORG2", name="Org 2", is_public=True)
        mem = UserOrganizationMembership.objects.create(
            user=self.user_auth,
            organization=org2,
            organization_role=role,
            is_primary=True,
            status="ACTIVE"
        )
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertNotIn("DS-IOR", codes)
        
        # 4. Auth with ACTIVE membership in associated org DOES see IOR
        mem.organization = org
        mem.save()
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertIn("DS-IOR", codes)
        
        # 5. INACTIVE membership doesn't see IOR
        mem.status = "INACTIVE"
        mem.save()
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertNotIn("DS-IOR", codes)
        
        # 6. DELETED membership doesn't see IOR
        mem.status = "DELETED"
        mem.save()
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertNotIn("DS-IOR", codes)
        
        # 7. Expired membership doesn't see IOR
        mem.status = "ACTIVE"
        mem.valid_until = timezone.now().date() - datetime.timedelta(days=1)
        mem.save()
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertNotIn("DS-IOR", codes)
        
        # 8. Staff sees IOR anyway
        self.client.force_authenticate(user=self.user_staff)
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertIn("DS-IOR", codes)

    def test_api_rsi_visibility_logic(self):
        from core.models import DataSourceResponsibilityAssignment, GovernanceRole, DataSourcePermissionGrant, UserOrganizationMembership, OrganizationRole, Organization, DataSourceOrganization
        from django.utils import timezone
        import datetime
        
        # 1. Anon doesn't see RSI
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 401)
        
        # 2. Auth normal user doesn't see RSI
        self.client.force_authenticate(user=self.user_auth)
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertNotIn("DS-RSI", codes)
        
        # 3. created_by ONLY doesn't see RSI
        user_creator = User.objects.create_user(username="creator_user_api", password="password")
        ds_rsi_creator = DataSource.objects.create(
            code="DS-RSI-CREATOR-API", name="DS RSI Creator API", status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_rsi, created_by=user_creator, data_source_type=self.ds_type
        )
        self.client.force_authenticate(user=user_creator)
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertNotIn("DS-RSI-CREATOR-API", codes)
        
        # 4. UserOrganizationMembership only doesn't see RSI
        org = Organization.objects.create(code="ORG1_RSI", name="Organization 1 RSI", is_public=True)
        role_org = OrganizationRole.objects.create(code="MEMBER_RSI", name="Member RSI", status="ACTIVE")
        UserOrganizationMembership.objects.create(
            user=self.user_auth,
            organization=org,
            organization_role=role_org,
            is_primary=True,
            status="ACTIVE"
        )
        DataSourceOrganization.objects.create(datasource=self.ds_rsi, organization=org)
        
        self.client.force_authenticate(user=self.user_auth)
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertNotIn("DS-RSI", codes)
        
        # 5. ResponsibilityAssignment active DOES see RSI
        gov_role = GovernanceRole.objects.create(code="DATA_OWNER", name="Data Owner")
        assignment = DataSourceResponsibilityAssignment.objects.create(
            datasource=self.ds_rsi,
            user=self.user_auth,
            role=gov_role,
            valid_from=timezone.now() - datetime.timedelta(days=1)
        )
        
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertIn("DS-RSI", codes)
        
        # 6. ResponsibilityAssignment revoked NO ve RSI
        assignment.revoked_at = timezone.now()
        assignment.save()
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertNotIn("DS-RSI", codes)
        
        # 7. PermissionGrant active READ DOES NOT see RSI
        grant = DataSourcePermissionGrant.objects.create(
            datasource=self.ds_rsi,
            subject_user=self.user_auth,
            permission=DataSourcePermissionGrant.Permission.READ,
            status=DataSourcePermissionGrant.Status.ACTIVE,
            valid_from=timezone.now() - datetime.timedelta(days=1)
        )
        
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertNotIn("DS-RSI", codes)
        
        # 7.1. PermissionGrant active WRITE DOES see RSI
        grant.permission = DataSourcePermissionGrant.Permission.WRITE
        grant.save()
        
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertIn("DS-RSI", codes)
        
        # 8. PermissionGrant revoked/expired NO ve RSI
        grant.status = DataSourcePermissionGrant.Status.EXPIRED
        grant.expired_at = timezone.now()
        grant.save()
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertNotIn("DS-RSI", codes)
        
        # 9. Staff/superuser DOES see RSI
        self.client.force_authenticate(user=self.user_staff)
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item["code"] for item in results]
        self.assertIn("DS-RSI", codes)


    # ==== RES ====
    def test_res_list_anonymous_hidden(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 401)

    def test_res_list_authenticated_without_grant_hidden(self):
        self.client.force_authenticate(user=self.user_auth)
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item['code'] for item in results]
        self.assertNotIn('DS-RES', codes)

    def test_res_direct_grant_read_visible(self):
        from core.models.dataSourcePermissionGrant import DataSourcePermissionGrant
        DataSourcePermissionGrant.objects.create(
            datasource=self.ds_res,
            subject_user=self.user_auth,
            permission=DataSourcePermissionGrant.Permission.READ,
            status=DataSourcePermissionGrant.Status.ACTIVE,
        )
        self.client.force_authenticate(user=self.user_auth)
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item['code'] for item in results]
        self.assertIn('DS-RES', codes)

    def test_res_group_grant_read_visible(self):
        from core.models.accessGroup import AccessGroup
        from core.models.accessGroupMember import AccessGroupMember
        from core.models.dataSourcePermissionGrant import DataSourcePermissionGrant
        
        group = AccessGroup.objects.create(code='g1', name='Group 1')
        AccessGroupMember.objects.create(user=self.user_auth, group=group, status='ACTIVE')
        
        DataSourcePermissionGrant.objects.create(
            datasource=self.ds_res,
            subject_group=group,
            permission=DataSourcePermissionGrant.Permission.READ,
            status=DataSourcePermissionGrant.Status.ACTIVE,
        )
        self.client.force_authenticate(user=self.user_auth)
        response = self.client.get(self.list_url)
        results = response.data.get("results", []) if isinstance(response.data, dict) else response.data
        codes = [item['code'] for item in results]
        self.assertIn('DS-RES', codes)

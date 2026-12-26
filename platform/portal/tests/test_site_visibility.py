from django.test import TestCase, RequestFactory
from django.urls import reverse
from django.contrib.auth import get_user_model
from core.models import DataSource, VisibilityLevel, DataSourceType, Organization, DataSourceOrganization, DataDomain, DataSourceDomain

User = get_user_model()

class SiteVisibilityTests(TestCase):
    def setUp(self):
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
        self.user_anon = None # We will use client.logout()
        self.user_auth = User.objects.create_user(username="auth_user", password="password")
        self.user_staff = User.objects.create_superuser(username="staff_user", password="password", is_staff=True)

        # Create DataSources (All PUBLISHED to ensure visibility logic doesn't depend on status)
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
        
        self.org = Organization.objects.create(code="ORG1", name="Organization 1", is_public=True)
        DataSourceOrganization.objects.create(datasource=self.ds_pub, organization=self.org)
        DataSourceOrganization.objects.create(datasource=self.ds_int, organization=self.org)
        DataSourceOrganization.objects.create(datasource=self.ds_res, organization=self.org)
        
        self.domain = DataDomain.objects.create(code="DOM1", name="Domain 1", is_public=True)
        DataSourceDomain.objects.create(datasource=self.ds_pub, domain=self.domain)
        DataSourceDomain.objects.create(datasource=self.ds_int, domain=self.domain)
        DataSourceDomain.objects.create(datasource=self.ds_res, domain=self.domain)
        
        self.list_url = reverse("datasource_list")
        self.pub_detail_url = reverse("datasource_detail", kwargs={"code": self.ds_pub.code})
        self.res_detail_url = reverse("datasource_detail", kwargs={"code": self.ds_res.code})

    def test_anon_user_sees_only_pub(self):
        self.client.logout()
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        datasources = response.context["datasources"].object_list
        codes = [ds.code for ds in datasources]
        
        self.assertIn("DS-PUB", codes)
        self.assertNotIn("DS-INT", codes)
        self.assertNotIn("DS-IOR", codes)
        self.assertNotIn("DS-RSI", codes)
        self.assertNotIn("DS-RES", codes)

    def test_auth_user_sees_pub_and_int(self):
        self.client.login(username="auth_user", password="password")
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        datasources = response.context["datasources"].object_list
        codes = [ds.code for ds in datasources]
        
        self.assertIn("DS-PUB", codes)
        self.assertIn("DS-INT", codes)
        self.assertNotIn("DS-IOR", codes)  # Fail-closed for V1
        self.assertNotIn("DS-RSI", codes)  # Fail-closed for V1
        self.assertNotIn("DS-RES", codes)  # Fail-closed for V1

    def test_staff_user_sees_all(self):
        self.client.login(username="staff_user", password="password")
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        datasources = response.context["datasources"].object_list
        codes = [ds.code for ds in datasources]
        
        self.assertIn("DS-PUB", codes)
        self.assertIn("DS-INT", codes)
        self.assertIn("DS-IOR", codes)
        self.assertIn("DS-RSI", codes)
        self.assertIn("DS-RES", codes)

    def test_detail_view_returns_404_if_restricted(self):
        self.client.logout()
        response = self.client.get(self.res_detail_url)
        self.assertEqual(response.status_code, 404)  # Must be 404, not 403 or 200
        
        response_pub = self.client.get(self.pub_detail_url)
        self.assertEqual(response_pub.status_code, 200)

    def test_home_counts_respect_visibility(self):
        self.client.logout()
        home_url = reverse("inicio")
        response = self.client.get(home_url)
        self.assertEqual(response.status_code, 200)
        
        # Anon should only see 1 published datasource (PUB)
        count_datasets = response.context["count_datasets"]
        self.assertEqual(count_datasets, 1)
        
        self.client.login(username="auth_user", password="password")
        response = self.client.get(home_url)
        # Auth should see 2 published datasources (PUB, INT)
        count_datasets = response.context["count_datasets"]
        self.assertEqual(count_datasets, 2)

    def test_organization_details_visibility(self):
        org_url = reverse("organization_details", kwargs={"code": "ORG1"})
        
        # Anon user
        self.client.logout()
        response = self.client.get(org_url)
        self.assertEqual(response.status_code, 200)
        datasources = response.context["datasources"].object_list
        codes = [ds.code for ds in datasources]
        self.assertIn("DS-PUB", codes)
        self.assertNotIn("DS-INT", codes)
        self.assertNotIn("DS-RES", codes)
        
        # Auth user
        self.client.login(username="auth_user", password="password")
        response = self.client.get(org_url)
        self.assertEqual(response.status_code, 200)
        datasources = response.context["datasources"].object_list
        codes = [ds.code for ds in datasources]
        self.assertIn("DS-PUB", codes)
        self.assertIn("DS-INT", codes)
        self.assertNotIn("DS-RES", codes)

    def test_datadomain_details_visibility(self):
        domain_url = reverse("datadomain_details", kwargs={"code": "DOM1"})
        
        # Anon user
        self.client.logout()
        response = self.client.get(domain_url)
        self.assertEqual(response.status_code, 200)
        datasources = response.context["datasources"].object_list
        codes = [ds.code for ds in datasources]
        self.assertIn("DS-PUB", codes)
        self.assertNotIn("DS-INT", codes)
        self.assertNotIn("DS-RES", codes)

    def test_ior_visibility_fail_closed(self):
        # Anon user
        self.client.logout()
        response = self.client.get(self.list_url)
        datasources = response.context["datasources"].object_list
        codes = [ds.code for ds in datasources]
        self.assertNotIn("DS-IOR", codes)
        
        # Auth normal user
        self.client.login(username="auth_user", password="password")
        response = self.client.get(self.list_url)
        datasources = response.context["datasources"].object_list
        codes = [ds.code for ds in datasources]
        self.assertNotIn("DS-IOR", codes)
        
        # Staff user
        self.client.login(username="staff_user", password="password")
        response = self.client.get(self.list_url)
        datasources = response.context["datasources"].object_list
        codes = [ds.code for ds in datasources]
        self.assertIn("DS-IOR", codes)

    def test_ior_visibility_membership_logic(self):
        from core.models import OrganizationRole, UserOrganizationMembership
        from django.utils import timezone
        import datetime
        
        # We need a role
        role = OrganizationRole.objects.create(code="MEMBER", name="Member", status="ACTIVE")
        
        # 1. Anon doesn't see IOR
        self.client.logout()
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertNotIn("DS-IOR", codes)
        
        # 2. Auth without membership doesn't see IOR
        self.client.login(username="auth_user", password="password")
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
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
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertNotIn("DS-IOR", codes)
        
        # 4. Auth with ACTIVE membership in associated org DOES see IOR
        mem.organization = self.org
        mem.save()
        DataSourceOrganization.objects.create(datasource=self.ds_ior, organization=self.org)
        
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertIn("DS-IOR", codes)
        
        # 5. INACTIVE membership doesn't see IOR
        mem.status = "INACTIVE"
        mem.save()
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertNotIn("DS-IOR", codes)
        
        # 6. DELETED membership doesn't see IOR
        mem.status = "DELETED"
        mem.save()
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertNotIn("DS-IOR", codes)
        
        # 7. Expired membership doesn't see IOR
        mem.status = "ACTIVE"
        mem.valid_until = timezone.now().date() - datetime.timedelta(days=1)
        mem.save()
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertNotIn("DS-IOR", codes)
        
        # 8. Staff sees IOR anyway
        self.client.login(username="staff_user", password="password")
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertIn("DS-IOR", codes)

    def test_rsi_visibility_logic(self):
        from core.models import DataSourceResponsibilityAssignment, GovernanceRole, DataSourcePermissionGrant, UserOrganizationMembership, OrganizationRole
        from django.utils import timezone
        import datetime
        
        # 1. Anon doesn't see RSI
        self.client.logout()
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertNotIn("DS-RSI", codes)
        
        # 2. Auth normal user doesn't see RSI
        self.client.login(username="auth_user", password="password")
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertNotIn("DS-RSI", codes)
        
        # 3. created_by ONLY doesn't see RSI
        # Let's create a specific user that is created_by but has no other relation
        user_creator = User.objects.create_user(username="creator_user", password="password")
        ds_rsi_creator = DataSource.objects.create(
            code="DS-RSI-CREATOR", name="DS RSI Creator", status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_rsi, created_by=user_creator, data_source_type=self.ds_type
        )
        self.client.login(username="creator_user", password="password")
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertNotIn("DS-RSI-CREATOR", codes)
        
        # 4. UserOrganizationMembership only doesn't see RSI
        role_org = OrganizationRole.objects.create(code="MEMBER", name="Member", status="ACTIVE")
        UserOrganizationMembership.objects.create(
            user=self.user_auth,
            organization=self.org,
            organization_role=role_org,
            is_primary=True,
            status="ACTIVE"
        )
        DataSourceOrganization.objects.create(datasource=self.ds_rsi, organization=self.org)
        
        self.client.login(username="auth_user", password="password")
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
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
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertIn("DS-RSI", codes)
        
        # 6. ResponsibilityAssignment revoked NO ve RSI
        assignment.revoked_at = timezone.now()
        assignment.save()
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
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
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertNotIn("DS-RSI", codes)

        # 7.1. PermissionGrant active WRITE DOES see RSI
        grant.permission = DataSourcePermissionGrant.Permission.WRITE
        grant.save()

        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertIn("DS-RSI", codes)
        
        # 8. PermissionGrant revoked/expired NO ve RSI
        grant.status = DataSourcePermissionGrant.Status.EXPIRED
        grant.expired_at = timezone.now()
        grant.save()
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertNotIn("DS-RSI", codes)
        
        # 9. Staff/superuser DOES see RSI
        self.client.login(username="staff_user", password="password")
        response = self.client.get(self.list_url)
        codes = [ds.code for ds in response.context["datasources"].object_list]
        self.assertIn("DS-RSI", codes)


    # ==== RES ====
    def test_res_anonymous_denied(self):
        self.client.logout()
        response = self.client.get(self.res_detail_url)
        self.assertEqual(response.status_code, 404)

    def test_res_authenticated_without_grant_denied(self):
        self.client.login(username='auth_user', password='password')
        response = self.client.get(self.res_detail_url)
        self.assertEqual(response.status_code, 404)

    def test_res_direct_grant_read_allowed(self):
        from core.models.dataSourcePermissionGrant import DataSourcePermissionGrant
        DataSourcePermissionGrant.objects.create(
            datasource=self.ds_res,
            subject_user=self.user_auth,
            permission=DataSourcePermissionGrant.Permission.READ,
            status=DataSourcePermissionGrant.Status.ACTIVE,
        )
        self.client.login(username='auth_user', password='password')
        response = self.client.get(self.res_detail_url)
        self.assertEqual(response.status_code, 200)

    def test_res_group_grant_read_allowed(self):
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
        self.client.login(username='auth_user', password='password')
        response = self.client.get(self.res_detail_url)
        self.assertEqual(response.status_code, 200)

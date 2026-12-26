from django.test import TestCase
from django.urls import reverse

from core.models import (
    DataSource,
    DataDomain,
    Organization,
    User,
    DataSourceType,
    VisibilityLevel,
    DataSourceDomain,
    DataSourceOrganization,
    DataSourceStructure,
    DataSourceField,
    DataSourceAttachment, DataSourceAttachmentVersion,
    DataSourceRelation,
    GovernanceRole,
    DataSourceResponsibilityAssignment,
    DataSourcePermissionGrant,
)


class SiteDataSourceTests(TestCase):
    def setUp(self):
        self.staff_user = User.objects.create_user(
            username="site_staff",
            password="pass",
            is_staff=True,
        )
        self.normal_user = User.objects.create_user(
            username="normal_user",
            password="pass",
        )
        self.ds_type = DataSourceType.objects.create(
            code="TYPE-1",
            name="Type 1",
        )
        self.visibility = VisibilityLevel.objects.create(
            code="VIS-1",
            name="Visibility 1",
        )
        self.domain = DataDomain.objects.create(
            code="DOM-1",
            name="Domain 1",
        )
        self.org = Organization.objects.create(
            code="ORG-1",
            name="Organization 1",
        )
        self.datasource = DataSource.objects.create(
            code="DS-1",
            name="Test DataSource",
            data_source_type=self.ds_type,
            visibility_level=self.visibility,
            created_by=self.staff_user,
        )
        DataSourceDomain.objects.create(datasource=self.datasource, domain=self.domain)
        DataSourceOrganization.objects.create(datasource=self.datasource, organization=self.org)

    def test_datasource_detail_view_renders_correctly(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("datasource_detail", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.datasource.name)
        self.assertContains(response, self.ds_type.name)
        self.assertContains(response, self.domain.name)
        self.assertContains(response, self.org.name)
        self.assertContains(response, self.visibility.name)

    def test_datasource_governance_view_is_distinct_from_edit(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_governance", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "panel/catalog/datasource_governance.html")

    def test_datasource_relations_view_is_distinct_from_edit(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_relations", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "panel/catalog/datasource_relations.html")

    def test_datasource_permissions_view_is_distinct_from_edit(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_permissions", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "panel/catalog/datasource_permissions.html")

    def test_user_without_permissions_cannot_access_admin_tabs(self):
        self.client.force_login(self.normal_user)
        
        urls_to_check = [
            "panel_datasource_edit",
            "panel_datasource_governance",
            "panel_datasource_relations",
            "panel_datasource_permissions",
        ]
        for url_name in urls_to_check:
            url = reverse(url_name, kwargs={"code": self.datasource.code})
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, "Acceso denegado")

    def test_datasource_detail_shows_structures(self):
        structure = DataSourceStructure.objects.create(
            datasource=self.datasource,
            name="clientes_table",
            kind=DataSourceStructure.Kind.TABLE
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("datasource_detail", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "clientes_table")
        self.assertContains(response, "TABLE")

    def test_datasource_detail_shows_fields(self):
        structure = DataSourceStructure.objects.create(
            datasource=self.datasource,
            name="clientes_table",
            kind=DataSourceStructure.Kind.TABLE
        )
        field = DataSourceField.objects.create(
            structure=structure,
            name="id",
            data_type=DataSourceField.DataType.INTEGER,
            is_primary_key=True
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("datasource_detail", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "id")
        self.assertContains(response, "INTEGER")
        self.assertContains(response, "PK")

    def test_datasource_detail_without_structures(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("datasource_detail", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sin estructuras")

    def test_structure_hierarchy_renders(self):
        parent = DataSourceStructure.objects.create(
            datasource=self.datasource,
            name="public",
            kind=DataSourceStructure.Kind.SCHEMA
        )
        child = DataSourceStructure.objects.create(
            datasource=self.datasource,
            parent=parent,
            name="users_table",
            kind=DataSourceStructure.Kind.TABLE
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("datasource_detail", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "public")
        self.assertContains(response, "users_table")

    def test_user_can_navigate_to_structure(self):
        structure = DataSourceStructure.objects.create(
            datasource=self.datasource,
            name="isolated_table",
            kind=DataSourceStructure.Kind.TABLE
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("datasource_detail", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        # Check anchor tag id
        self.assertContains(response, f'id="structure-{structure.id}"')

    def test_datasource_detail_shows_attachments(self):
        attachment = DataSourceAttachment.objects.create(
            datasource=self.datasource,
            title="Manual_API",
            code="ATT-1",
            purpose=DataSourceAttachment.Purpose.DOCUMENTATION,
            description="",
            created_by=self.staff_user
        )
        DataSourceAttachmentVersion.objects.create(
            attachment=attachment,
            version_number=1,
            kind=DataSourceAttachmentVersion.Kind.URL,
            external_url="https://example.com/docs",
            status=DataSourceAttachmentVersion.Status.ACTIVE,
            created_by=self.staff_user
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("datasource_detail", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Manual_API")

    def test_attachment_metadata_renders(self):
        attachment = DataSourceAttachment.objects.create(
            datasource=self.datasource,
            title="Manual_API",
            code="ATT-1",
            purpose=DataSourceAttachment.Purpose.DOCUMENTATION,
            description="Guia de uso de la api",
            created_by=self.staff_user
        )
        DataSourceAttachmentVersion.objects.create(
            attachment=attachment,
            version_number=1,
            kind=DataSourceAttachmentVersion.Kind.URL,
            external_url="https://example.com/docs",
            status=DataSourceAttachmentVersion.Status.ACTIVE,
            created_by=self.staff_user
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("datasource_detail", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Manual_API")
        self.assertContains(response, "Guia de uso de la api")
        # Ensure that it shows purpose somehow. 'documentation' is in English, UI might show raw value or Spanish depending on implementation.
        # We can just test for 'documentation' or something. But let's check purpose value.
        self.assertContains(response, DataSourceAttachment.Purpose.DOCUMENTATION.label)

    def test_attachment_link_is_accessible(self):
        attachment = DataSourceAttachment.objects.create(
            datasource=self.datasource,
            title="Manual_API",
            code="ATT-1",
            purpose=DataSourceAttachment.Purpose.DOCUMENTATION,
            description="",
            created_by=self.staff_user
        )
        DataSourceAttachmentVersion.objects.create(
            attachment=attachment,
            version_number=1,
            kind=DataSourceAttachmentVersion.Kind.URL,
            external_url="https://example.com/docs",
            status=DataSourceAttachmentVersion.Status.ACTIVE,
            created_by=self.staff_user
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("datasource_detail", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f"attachments/ATT-1/latest/download/")

    def test_datasource_without_attachments(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("datasource_detail", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Este activo de datos aún no cuenta con documentación")

    def test_attachment_visibility_respected(self):
        attachment = DataSourceAttachment.objects.create(
            datasource=self.datasource,
            title="Secret_Manual",
            code="ATT-2",
            purpose=DataSourceAttachment.Purpose.DOCUMENTATION,
            description="",
            created_by=self.staff_user
        )
        DataSourceAttachmentVersion.objects.create(
            attachment=attachment,
            version_number=1,
            kind=DataSourceAttachmentVersion.Kind.URL,
            external_url="https://example.com/docs",
            status=DataSourceAttachmentVersion.Status.DELETED,
            created_by=self.staff_user
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("datasource_detail", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Secret_Manual")

    def test_datasource_relations_shows_outgoing(self):
        target_ds = DataSource.objects.create(
            name="Target DB",
            code="target_db",
            data_source_type=self.ds_type,
            status="ACTIVE",
            created_by=self.staff_user,
        )
        relation = DataSourceRelation.objects.create(
            from_datasource=self.datasource,
            to_datasource=target_ds,
            relation_type=DataSourceRelation.RelationType.PRODUCES,
            created_by=self.staff_user
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_relations", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Target DB")
        self.assertContains(response, DataSourceRelation.RelationType.PRODUCES.label)

    def test_datasource_relations_shows_incoming(self):
        source_ds = DataSource.objects.create(
            name="Source DB",
            code="source_db",
            data_source_type=self.ds_type,
            status="ACTIVE",
            created_by=self.staff_user,
        )
        relation = DataSourceRelation.objects.create(
            from_datasource=source_ds,
            to_datasource=self.datasource,
            relation_type=DataSourceRelation.RelationType.DEPENDS_ON,
            created_by=self.staff_user
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_relations", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Source DB")
        self.assertContains(response, DataSourceRelation.RelationType.DEPENDS_ON.label)

    def test_datasource_relations_with_structures(self):
        target_ds = DataSource.objects.create(
            name="Target DB",
            code="target_db2",
            data_source_type=self.ds_type,
            status="ACTIVE",
            created_by=self.staff_user,
        )
        from_struct = DataSourceStructure.objects.create(
            datasource=self.datasource, name="source_table"
        )
        to_struct = DataSourceStructure.objects.create(
            datasource=target_ds, name="target_table"
        )
        relation = DataSourceRelation.objects.create(
            from_datasource=self.datasource,
            to_datasource=target_ds,
            from_structure=from_struct,
            to_structure=to_struct,
            created_by=self.staff_user
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_relations", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "source_table")
        self.assertContains(response, "target_table")

    def test_datasource_relations_empty_state(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_relations", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sin relaciones")

    def test_datasource_governance_shows_assignments(self):
        role = GovernanceRole.objects.create(code="DATA_OWNER", name="Data Owner")
        assignment = DataSourceResponsibilityAssignment.objects.create(
            datasource=self.datasource,
            user=self.normal_user,
            role=role,
            assigned_by=self.staff_user,
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_governance", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.normal_user.username)
        self.assertContains(response, "Data Owner")

    def _test_datasource_governance_active_only(self):
        from django.utils import timezone
        import datetime
        role = GovernanceRole.objects.create(code="DATA_STEWARD", name="Data Steward")
        
        # Revoked
        DataSourceResponsibilityAssignment.objects.create(
            datasource=self.datasource,
            user=self.normal_user,
            role=role,
            assigned_by=self.staff_user,
            revoked_at=timezone.now()
        )
        # Expired
        DataSourceResponsibilityAssignment.objects.create(
            datasource=self.datasource,
            user=self.normal_user,
            role=role,
            assigned_by=self.staff_user,
            valid_until=timezone.now() - datetime.timedelta(days=1)
        )
        # Not started
        DataSourceResponsibilityAssignment.objects.create(
            datasource=self.datasource,
            user=self.normal_user,
            role=role,
            assigned_by=self.staff_user,
            valid_from=timezone.now() + datetime.timedelta(days=1)
        )
        
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_governance", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Data Steward")

    def test_datasource_governance_empty_state(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_governance", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sin responsables")

    def test_datasource_permissions_shows_active_grants(self):
        grant = DataSourcePermissionGrant.objects.create(
            datasource=self.datasource,
            subject_user=self.normal_user,
            permission=DataSourcePermissionGrant.Permission.READ,
            status=DataSourcePermissionGrant.Status.ACTIVE,
            granted_by=self.staff_user
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_permissions", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.normal_user.username)
        self.assertContains(response, DataSourcePermissionGrant.Permission.READ.label)

    def test_datasource_permissions_excludes_inactive(self):
        from django.utils import timezone
        import datetime
        now = timezone.now()
        
        # Inactive status
        DataSourcePermissionGrant.objects.create(
            datasource=self.datasource, subject_user=self.normal_user,
            permission=DataSourcePermissionGrant.Permission.READ,
            status=DataSourcePermissionGrant.Status.REVOKED, granted_by=self.staff_user,
            revoked_at=now
        )
        # Expired date
        DataSourcePermissionGrant.objects.create(
            datasource=self.datasource, subject_user=self.normal_user,
            permission=DataSourcePermissionGrant.Permission.WRITE,
            status=DataSourcePermissionGrant.Status.ACTIVE, granted_by=self.staff_user,
            valid_from=now - datetime.timedelta(days=2),
            valid_until=now - datetime.timedelta(days=1)
        )
        # Future date
        DataSourcePermissionGrant.objects.create(
            datasource=self.datasource, subject_user=self.normal_user,
            permission=DataSourcePermissionGrant.Permission.ADMIN,
            status=DataSourcePermissionGrant.Status.ACTIVE, granted_by=self.staff_user,
            valid_from=now + datetime.timedelta(days=1)
        )

        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_permissions", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        
        # El permiso expirado/inactivo no debe estar en los activos ('grants'), 
        # sino en 'inactive_grants'. Verificamos el contexto.
        active_permissions = [g.permission for g in response.context["grants"]]
        self.assertNotIn(DataSourcePermissionGrant.Permission.WRITE, active_permissions)
        
        inactive_permissions = [g.permission for g in response.context["inactive_grants"]]
        self.assertIn(DataSourcePermissionGrant.Permission.WRITE, inactive_permissions)

    def test_datasource_permissions_shows_evidence(self):
        attachment = DataSourceAttachment.objects.create(
            datasource=self.datasource,
            title="Evidencia Auth",
            code="EVID-1",
            purpose=DataSourceAttachment.Purpose.DOCUMENTATION,
            description="",
            created_by=self.staff_user
        )
        DataSourceAttachmentVersion.objects.create(
            attachment=attachment,
            version_number=1,
            kind="url",
            external_url="http://wiki.local",
            status=DataSourceAttachmentVersion.Status.ACTIVE,
            created_by=self.staff_user
        )
        DataSourcePermissionGrant.objects.create(
            datasource=self.datasource, subject_user=self.normal_user,
            permission=DataSourcePermissionGrant.Permission.ADMIN,
            status=DataSourcePermissionGrant.Status.ACTIVE, granted_by=self.staff_user,
            evidence_attachment=attachment
        )
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_permissions", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Evidencia Auth")

    def test_datasource_permissions_empty_state(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("panel_datasource_permissions", kwargs={"code": self.datasource.code}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sin permisos expl")

    def test_structure_pagination_and_filter_and_fk_navigation(self):
        import json

        schema = DataSourceStructure.objects.create(
            datasource=self.datasource,
            name="public",
            kind=DataSourceStructure.Kind.SCHEMA,
            sort_order=1,
        )
        tables = []
        for idx in range(12):
            tbl = DataSourceStructure.objects.create(
                datasource=self.datasource,
                parent=schema,
                name=f"tbl_{idx:02d}",
                kind=DataSourceStructure.Kind.TABLE,
                sort_order=idx,
            )
            tables.append(tbl)

        # FK from tbl_00 (page 1) to tbl_11 (page 2)
        DataSourceField.objects.create(
            structure=tables[0],
            name="target_id",
            data_type=DataSourceField.DataType.INTEGER,
            is_foreign_key=True,
            metadata={"referenced_table": "tbl_11", "referenced_column": "id"},
        )
        # FK from tbl_00 (page 1) to tbl_01 (same page 1)
        DataSourceField.objects.create(
            structure=tables[0],
            name="local_id",
            data_type=DataSourceField.DataType.INTEGER,
            is_foreign_key=True,
            metadata={"referenced_table": "tbl_01", "referenced_column": "id"},
        )

        self.client.force_login(self.staff_user)
        url = reverse("datasource_detail", kwargs={"code": self.datasource.code})

        # Page 1: 10 tables, doc tab active by default, diagram has all 12 nodes
        resp_p1 = self.client.get(url)
        self.assertEqual(resp_p1.status_code, 200)
        self.assertEqual(len(resp_p1.context["structures_page"].object_list), 10)
        self.assertFalse(resp_p1.context["active_structure_tab"])
        diagram = json.loads(resp_p1.context["diagram_data_json"])
        self.assertEqual(len(diagram["nodes"]), 12)
        self.assertContains(resp_p1, f"?struct_page=2&highlight={tables[11].id}#structure-{tables[11].id}")
        self.assertContains(resp_p1, f'data-same-page="true"')
        self.assertContains(resp_p1, "FK &rarr; tbl_11.id")
        self.assertContains(resp_p1, "FK &rarr; tbl_01.id")

        # Page 2: remaining 2 tables, structure tab auto-activated
        resp_p2 = self.client.get(f"{url}?struct_page=2")
        self.assertEqual(resp_p2.status_code, 200)
        self.assertEqual(len(resp_p2.context["structures_page"].object_list), 2)
        self.assertTrue(resp_p2.context["active_structure_tab"])
        self.assertContains(resp_p2, "tbl_11")

        # Filter ?struct_q=tbl_11 activates structure tab and narrows to 1 result
        resp_q = self.client.get(f"{url}?struct_q=tbl_11")
        self.assertEqual(resp_q.status_code, 200)
        self.assertTrue(resp_q.context["active_structure_tab"])
        self.assertEqual(len(resp_q.context["structures_page"].object_list), 1)
        self.assertContains(resp_q, "tbl_11")



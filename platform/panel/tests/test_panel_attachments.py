"""Functional UI tests for Panel DataSource & Artifact Attachments (versioned two-table model)."""

import pytest
from django.urls import reverse

from core.models import (
    Artifact,
    ArtifactAttachment,
    ArtifactAttachmentVersion,
    DataSource,
    DataSourceAttachment,
    DataSourceAttachmentVersion,
    DataSourceType,
    User,
    VisibilityLevel,
)


@pytest.fixture
def attachment_env(db):
    staff = User.objects.create_user(
        username="att_staff",
        email="att_staff@rl.local",
        password="Password123!",
        is_staff=True,
        is_superuser=True,
        login_habilitado=True,
    )
    regular = User.objects.create_user(
        username="att_regular",
        email="att_reg@rl.local",
        password="Password123!",
        is_staff=False,
        is_superuser=False,
        login_habilitado=True,
    )
    vis = VisibilityLevel.objects.create(code="PUB_ATT", name="Público")
    ds_type = DataSourceType.objects.create(code="pg_att", name="PostgreSQL")
    ds = DataSource.objects.create(
        code="DS-ATT-01",
        name="Clientes con Adjuntos",
        status=DataSource.Status.PUBLISHED,
        data_source_type=ds_type,
        visibility_level=vis,
        created_by=staff,
    )
    ds_att = DataSourceAttachment.objects.create(
        datasource=ds,
        code="att-ds-01",
        title="Diccionario Oficial",
        description="Versión inicial",
        purpose=DataSourceAttachment.Purpose.DATA_DICTIONARY,
        last_assigned_version_number=1,
        created_by=staff,
    )
    ds_ver = DataSourceAttachmentVersion.objects.create(
        attachment=ds_att,
        version_number=1,
        version_label="v1.0",
        kind=DataSourceAttachmentVersion.Kind.URL,
        status=DataSourceAttachmentVersion.Status.ACTIVE,
        external_url="https://docs.rl.local/dict.pdf",
        original_name="dict.pdf",
        created_by=staff,
    )

    art = Artifact.objects.create(
        name="Pipeline con Adjuntos",
        description="ETL",
        status=Artifact.Status.CREATED,
        owner=staff,
        created_by=staff,
    )
    art_att = ArtifactAttachment.objects.create(
        artifact=art,
        code="att-art-01",
        title="DAG Principal",
        description="DAG v1",
        purpose=ArtifactAttachment.Purpose.SCRIPT,
        last_assigned_version_number=1,
        created_by=staff,
    )
    art_ver = ArtifactAttachmentVersion.objects.create(
        attachment=art_att,
        version_number=1,
        version_label="v1.0",
        kind=ArtifactAttachmentVersion.Kind.URL,
        status=ArtifactAttachmentVersion.Status.ACTIVE,
        external_url="https://git.rl.local/dag.py",
        original_name="dag.py",
        created_by=staff,
    )
    return {
        "staff": staff,
        "regular": regular,
        "ds": ds,
        "ds_att": ds_att,
        "ds_ver": ds_ver,
        "art": art,
        "art_att": art_att,
        "art_ver": art_ver,
    }


@pytest.mark.django_db
class TestPanelAttachments:
    def test_regular_user_denied_on_datasource_and_artifact_attachments(self, client, attachment_env):
        regular = attachment_env["regular"]
        ds = attachment_env["ds"]
        art = attachment_env["art"]

        client.force_login(regular)
        resp_ds = client.get(
            reverse("panel_datasource_attachments", kwargs={"datasource_code": ds.code})
        )
        assert "portal/acceso_denegado.html" in [t.name for t in resp_ds.templates]

        resp_art = client.get(
            reverse("panel_artifact_attachments", kwargs={"artifact_id": art.id})
        )
        assert "portal/acceso_denegado.html" in [t.name for t in resp_art.templates]

    # ------------------------------------------------------------------
    # DataSource Attachments CRUD + Versioning + Downloads
    # ------------------------------------------------------------------
    def test_datasource_attachments_list_renders_for_staff(self, client, attachment_env):
        client.force_login(attachment_env["staff"])
        resp = client.get(
            reverse(
                "panel_datasource_attachments",
                kwargs={"datasource_code": attachment_env["ds"].code},
            )
        )
        assert resp.status_code == 200
        attachments = resp.context["attachments"]
        assert len(attachments) == 1
        assert attachments[0].code == "att-ds-01"
        assert attachments[0].version_count == 1
        assert "Diccionario Oficial" in resp.content.decode("utf-8")

    def test_datasource_attachment_create_url_creates_family_and_v1(self, client, attachment_env):
        client.force_login(attachment_env["staff"])
        ds = attachment_env["ds"]
        url = reverse("panel_datasource_attachment_create", kwargs={"datasource_code": ds.code})

        get_resp = client.get(url)
        assert get_resp.status_code == 200

        post_resp = client.post(
            url,
            {
                "attachment_mode": "url",
                "title": "Contrato de Datos SLA",
                "description": "Acuerdo de nivel de servicio",
                "purpose": DataSourceAttachment.Purpose.CONTRACT,
                "version_label": "v1.0-sla",
                "status": DataSourceAttachmentVersion.Status.ACTIVE,
                "external_url": "https://docs.rl.local/sla",
            },
        )
        assert post_resp.status_code == 302
        created = DataSourceAttachment.objects.get(datasource=ds, title="Contrato de Datos SLA")
        assert created.code == "contrato-de-datos-sla"
        assert created.last_assigned_version_number == 1
        versions = list(created.versions.all())
        assert len(versions) == 1
        assert versions[0].version_number == 1
        assert versions[0].version_label == "v1.0-sla"
        assert versions[0].kind == DataSourceAttachmentVersion.Kind.URL
        assert versions[0].status == DataSourceAttachmentVersion.Status.ACTIVE
        assert versions[0].external_url == "https://docs.rl.local/sla"

    def test_datasource_attachment_edit_updates_family_and_active_version(self, client, attachment_env):
        client.force_login(attachment_env["staff"])
        ds = attachment_env["ds"]
        ds_att = attachment_env["ds_att"]
        url = reverse(
            "panel_datasource_attachment_edit",
            kwargs={"datasource_code": ds.code, "attachment_id": ds_att.id},
        )

        get_resp = client.get(url)
        assert get_resp.status_code == 200

        post_resp = client.post(
            url,
            {
                "attachment_mode": "url",
                "title": "Diccionario Oficial v1 Editado",
                "description": "Actualizado desde panel",
                "purpose": DataSourceAttachment.Purpose.DOCUMENTATION,
                "attachment_code": ds_att.code,
                "version_label": "v1.1",
                "status": DataSourceAttachmentVersion.Status.ACTIVE,
                "external_url": "https://docs.rl.local/dict-v1-1.pdf",
            },
        )
        assert post_resp.status_code == 302
        ds_att.refresh_from_db()
        assert ds_att.title == "Diccionario Oficial v1 Editado"
        assert ds_att.versions.count() == 1
        ver = ds_att.versions.first()
        assert ver.version_label == "v1.1"
        assert ver.external_url == "https://docs.rl.local/dict-v1-1.pdf"

    def test_datasource_attachment_versions_and_new_version_workflow(self, client, attachment_env):
        client.force_login(attachment_env["staff"])
        ds = attachment_env["ds"]
        ds_att = attachment_env["ds_att"]

        versions_url = reverse(
            "panel_datasource_attachment_versions",
            kwargs={"datasource_code": ds.code, "attachment_code": ds_att.code},
        )
        html_resp = client.get(versions_url)
        assert html_resp.status_code == 200
        assert "Diccionario Oficial" in html_resp.content.decode("utf-8")

        ajax_resp = client.get(versions_url, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        assert ajax_resp.status_code == 200
        assert "panel/catalog/includes/datasource_attachment_versions_table.html" in [
            t.name for t in ajax_resp.templates
        ]

        new_ver_url = reverse(
            "panel_datasource_attachment_new_version",
            kwargs={"datasource_code": ds.code, "attachment_code": ds_att.code},
        )
        get_new_resp = client.get(new_ver_url)
        assert get_new_resp.status_code == 200
        assert 'id="attachment-form-container"' in get_new_resp.content.decode("utf-8")

        post_new_resp = client.post(
            new_ver_url,
            {
                "attachment_mode": "url",
                "title": "Diccionario Oficial",
                "description": "Versión 2 con nuevos campos",
                "purpose": DataSourceAttachment.Purpose.DATA_DICTIONARY,
                "version_label": "v2.0",
                "status": DataSourceAttachmentVersion.Status.ACTIVE,
                "external_url": "https://docs.rl.local/dict-v2.pdf",
                "mark_obsolete": "1",
            },
        )
        assert post_new_resp.status_code == 302
        ds_att.refresh_from_db()
        assert ds_att.last_assigned_version_number == 2
        v1 = ds_att.versions.get(version_number=1)
        v2 = ds_att.versions.get(version_number=2)
        assert v1.status == DataSourceAttachmentVersion.Status.OBSOLETE
        assert v2.status == DataSourceAttachmentVersion.Status.ACTIVE
        assert v2.external_url == "https://docs.rl.local/dict-v2.pdf"

    def test_datasource_attachment_download_routes_and_soft_delete(self, client, attachment_env):
        client.force_login(attachment_env["staff"])
        ds = attachment_env["ds"]
        ds_att = attachment_env["ds_att"]

        canonical_resp = client.get(
            reverse(
                "panel_datasource_attachment_canonical",
                kwargs={
                    "datasource_code": ds.code,
                    "attachment_code": ds_att.code,
                    "version_ref": "latest",
                },
            )
        )
        assert canonical_resp.status_code == 302
        assert canonical_resp["Location"] == "https://docs.rl.local/dict.pdf"

        legacy_resp = client.get(
            reverse(
                "panel_datasource_attachment_download",
                kwargs={"datasource_code": ds.code, "attachment_id": ds_att.id},
            )
        )
        assert legacy_resp.status_code == 302
        assert f"/{ds_att.code}/1/download/" in legacy_resp["Location"]

        delete_resp = client.post(
            reverse(
                "panel_datasource_attachment_delete",
                kwargs={"datasource_code": ds.code, "attachment_id": ds_att.id},
            )
        )
        assert delete_resp.status_code == 302
        assert (
            ds_att.versions.exclude(status=DataSourceAttachmentVersion.Status.DELETED).count() == 0
        )

        list_resp = client.get(
            reverse("panel_datasource_attachments", kwargs={"datasource_code": ds.code})
        )
        assert list_resp.status_code == 200
        assert len(list_resp.context["attachments"]) == 0

    # ------------------------------------------------------------------
    # Artifact Attachments CRUD + Versioning + Downloads
    # ------------------------------------------------------------------
    def test_artifact_attachments_list_renders_for_staff(self, client, attachment_env):
        client.force_login(attachment_env["staff"])
        resp = client.get(
            reverse(
                "panel_artifact_attachments",
                kwargs={"artifact_id": attachment_env["art"].id},
            )
        )
        assert resp.status_code == 200
        attachments = resp.context["attachments"]
        assert len(attachments) == 1
        assert attachments[0].code == "att-art-01"
        assert attachments[0].version_count == 1
        assert "DAG Principal" in resp.content.decode("utf-8")

    def test_artifact_attachment_create_edit_new_version_and_delete(self, client, attachment_env):
        client.force_login(attachment_env["staff"])
        art = attachment_env["art"]

        # Create
        create_url = reverse("panel_artifact_attachment_create", kwargs={"artifact_id": art.id})
        resp_create = client.post(
            create_url,
            {
                "attachment_mode": "url",
                "title": "Runbook Operacional",
                "description": "Pasos de recuperación",
                "purpose": ArtifactAttachment.Purpose.DOCUMENTATION,
                "version_label": "v1.0",
                "status": ArtifactAttachmentVersion.Status.ACTIVE,
                "external_url": "https://wiki.rl.local/runbook",
            },
        )
        assert resp_create.status_code == 302
        created = ArtifactAttachment.objects.get(artifact=art, title="Runbook Operacional")
        assert created.code == "runbook-operacional"
        assert created.last_assigned_version_number == 1
        assert created.versions.count() == 1

        # Edit
        edit_url = reverse(
            "panel_artifact_attachment_edit",
            kwargs={"artifact_id": art.id, "attachment_id": created.id},
        )
        resp_edit = client.post(
            edit_url,
            {
                "attachment_mode": "url",
                "title": "Runbook Operacional Editado",
                "description": "Pasos actualizados",
                "purpose": ArtifactAttachment.Purpose.DOCUMENTATION,
                "attachment_code": created.code,
                "version_label": "v1.1",
                "status": ArtifactAttachmentVersion.Status.ACTIVE,
                "external_url": "https://wiki.rl.local/runbook-v1-1",
            },
        )
        assert resp_edit.status_code == 302
        created.refresh_from_db()
        assert created.title == "Runbook Operacional Editado"
        assert created.versions.first().external_url == "https://wiki.rl.local/runbook-v1-1"

        # Versions (HTML + AJAX)
        versions_url = reverse(
            "panel_artifact_attachment_versions",
            kwargs={"artifact_id": art.id, "attachment_code": created.code},
        )
        assert client.get(versions_url).status_code == 200
        ajax_resp = client.get(versions_url, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        assert ajax_resp.status_code == 200
        assert "panel/catalog/includes/artifact_attachment_versions_table.html" in [
            t.name for t in ajax_resp.templates
        ]

        # New version with mark_obsolete
        new_ver_url = reverse(
            "panel_artifact_attachment_new_version",
            kwargs={"artifact_id": art.id, "attachment_code": created.code},
        )
        resp_nv = client.post(
            new_ver_url,
            {
                "attachment_mode": "url",
                "title": "Runbook Operacional Editado",
                "description": "v2",
                "purpose": ArtifactAttachment.Purpose.DOCUMENTATION,
                "version_label": "v2.0",
                "status": ArtifactAttachmentVersion.Status.ACTIVE,
                "external_url": "https://wiki.rl.local/runbook-v2",
                "mark_obsolete": "1",
            },
        )
        assert resp_nv.status_code == 302
        created.refresh_from_db()
        assert created.last_assigned_version_number == 2
        assert created.versions.get(version_number=1).status == ArtifactAttachmentVersion.Status.OBSOLETE
        assert created.versions.get(version_number=2).status == ArtifactAttachmentVersion.Status.ACTIVE

        # Friendly download redirect uses attachment_code kwarg cleanly
        friendly_resp = client.get(
            reverse(
                "panel_artifact_attachment_friendly",
                kwargs={
                    "artifact_id": art.id,
                    "attachment_code": created.code,
                    "version_ref": "latest",
                    "attachment_name": "wrong-name",
                },
            )
        )
        assert friendly_resp.status_code == 302
        assert "runbook-operacional-editado" in friendly_resp["Location"]

        # Soft delete
        delete_url = reverse(
            "panel_artifact_attachment_delete",
            kwargs={"artifact_id": art.id, "attachment_id": created.id},
        )
        resp_del = client.post(delete_url)
        assert resp_del.status_code == 302
        assert (
            created.versions.exclude(status=ArtifactAttachmentVersion.Status.DELETED).count() == 0
        )

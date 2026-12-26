"""Functional tests for Panel Structure Time Machine & Archived Tables."""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from core.models import (
    DataSource,
    DataSourceField,
    DataSourceStructure,
    DataSourceStructureSnapshot,
    DataSourceType,
    SchemaConflict,
)

User = get_user_model()


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="history_staff",
        email="history_staff@rl.local",
        password="Password123!",
        is_staff=True,
        is_superuser=True,
        login_habilitado=True,
    )


@pytest.fixture
def owner_user(db):
    return User.objects.create_user(
        username="history_owner",
        email="history_owner@rl.local",
        password="Password123!",
        is_staff=False,
        is_superuser=False,
        login_habilitado=True,
    )


@pytest.fixture
def unauthorized_user(db):
    return User.objects.create_user(
        username="history_other",
        email="history_other@rl.local",
        password="Password123!",
        is_staff=False,
        is_superuser=False,
        login_habilitado=True,
    )


@pytest.fixture
def structure_history_setup(db, owner_user):
    ds_type, _ = DataSourceType.objects.get_or_create(
        code="POSTGRES",
        defaults={"name": "PostgreSQL"},
    )
    ds = DataSource.objects.create(
        code="DS-HISTORY",
        name="History DS",
        data_source_type=ds_type,
        status=DataSource.Status.PUBLISHED,
        created_by=owner_user,
    )
    active_table = DataSourceStructure.objects.create(
        datasource=ds,
        kind=DataSourceStructure.Kind.TABLE,
        name="invoices",
        display_name="Invoices",
        current_version="v1.2.0",
        created_by=owner_user,
    )
    archived_table = DataSourceStructure.objects.create(
        datasource=ds,
        kind=DataSourceStructure.Kind.TABLE,
        name="legacy_invoices",
        display_name="Legacy Invoices",
        status=DataSourceStructure.Status.DELETED,
        is_dropped_in_source=True,
        dropped_at=timezone.now(),
        current_version="v1.0.0",
        created_by=owner_user,
    )
    DataSourceField.objects.create(
        structure=active_table,
        name="invoice_id",
        data_type=DataSourceField.DataType.INTEGER,
        is_primary_key=True,
        created_by=owner_user,
    )
    snap_initial = DataSourceStructureSnapshot.objects.create(
        structure=active_table,
        version_label="v1.0.0",
        row_count=1000,
        size_bytes=65536,
        field_count=1,
        delta_rows=0,
        delta_bytes=0,
        change_type=DataSourceStructureSnapshot.ChangeType.INITIAL,
        change_summary="Initial baseline",
    )
    snap_latest = DataSourceStructureSnapshot.objects.create(
        structure=active_table,
        version_label="v1.2.0",
        row_count=1500,
        size_bytes=98304,
        field_count=2,
        delta_rows=500,
        delta_bytes=32768,
        change_type=DataSourceStructureSnapshot.ChangeType.MINOR_FEATURE,
        change_summary="+1 column, +500 rows",
    )
    conflict = SchemaConflict.objects.create(
        structure=active_table,
        field_name="tax_rate",
        conflict_type=SchemaConflict.ConflictType.TYPE_INCOMPATIBLE,
        status=SchemaConflict.Status.PENDING,
        catalog_value={"type": "INTEGER"},
        source_value={"type": "DECIMAL(5,2)"},
    )
    return ds, active_table, archived_table, snap_initial, snap_latest, conflict


@pytest.mark.django_db
class TestStructureHistoryAuthorization:
    def test_anonymous_and_unauthorized_denied(self, client, unauthorized_user, structure_history_setup):
        _, active_table, _, _, _, _ = structure_history_setup
        url = reverse("panel_structure_history", kwargs={"pk": active_table.pk})

        assert client.get(url).status_code == 403

        client.force_login(unauthorized_user)
        assert client.get(url).status_code == 403

    def test_owner_and_staff_allowed(self, client, owner_user, staff_user, structure_history_setup):
        _, active_table, _, _, _, _ = structure_history_setup
        url = reverse("panel_structure_history", kwargs={"pk": active_table.pk})

        client.force_login(owner_user)
        assert client.get(url).status_code == 200

        client.force_login(staff_user)
        assert client.get(url).status_code == 200


@pytest.mark.django_db
class TestStructureHistoryAndArchivedToggle:
    def test_history_renders_kpis_snapshots_and_conflicts(self, client, staff_user, structure_history_setup):
        _, active_table, _, _, _, _ = structure_history_setup
        client.force_login(staff_user)

        resp = client.get(reverse("panel_structure_history", kwargs={"pk": active_table.pk}))
        assert resp.status_code == 200
        html = resp.content.decode("utf-8")
        assert "v1.2.0" in html
        assert "1500" in html
        assert "+500 Δ filas" in html
        assert "+1 column, +500 rows" in html
        assert "tax_rate" in html

    def test_dropped_structure_shows_archive_banner(self, client, staff_user, structure_history_setup):
        _, _, archived_table, _, _, _ = structure_history_setup
        client.force_login(staff_user)

        resp = client.get(reverse("panel_structure_history", kwargs={"pk": archived_table.pk}))
        assert resp.status_code == 200
        html = resp.content.decode("utf-8")
        assert "Estructura archivada / eliminada en el motor origen" in html

    def test_structures_list_archived_toggle(self, client, staff_user, structure_history_setup):
        ds, active_table, archived_table, _, _, _ = structure_history_setup
        client.force_login(staff_user)
        url = reverse("panel_datasource_structures", kwargs={"code": ds.code})

        # Default: archived hidden
        resp_default = client.get(url)
        assert resp_default.status_code == 200
        items_default = list(resp_default.context["page_obj"].object_list)
        assert active_table in items_default
        assert archived_table not in items_default
        assert reverse("panel_structure_history", kwargs={"pk": active_table.pk}) in resp_default.content.decode("utf-8")

        # With show_archived=1: archived visible
        resp_archived = client.get(url, {"show_archived": "1"})
        assert resp_archived.status_code == 200
        items_archived = list(resp_archived.context["page_obj"].object_list)
        assert active_table in items_archived
        assert archived_table in items_archived
        assert "Archivada / Eliminada en BD" in resp_archived.content.decode("utf-8")

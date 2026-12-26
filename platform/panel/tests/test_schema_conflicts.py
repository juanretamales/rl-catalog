"""Functional tests for Panel Schema Conflict Resolution Center."""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from core.models import (
    DataSource,
    DataSourceField,
    DataSourceStructure,
    DataSourceType,
    SchemaConflict,
)

User = get_user_model()


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="conflict_staff",
        email="conflict_staff@rl.local",
        password="Password123!",
        is_staff=True,
        is_superuser=True,
        login_habilitado=True,
    )


@pytest.fixture
def regular_user(db):
    return User.objects.create_user(
        username="conflict_user",
        email="conflict_user@rl.local",
        password="Password123!",
        is_staff=False,
        is_superuser=False,
        login_habilitado=True,
    )


@pytest.fixture
def conflict_setup(db, staff_user):
    ds_type, _ = DataSourceType.objects.get_or_create(
        code="POSTGRES",
        defaults={"name": "PostgreSQL"},
    )
    ds = DataSource.objects.create(
        code="DS-CONFLICT",
        name="Conflict DS",
        data_source_type=ds_type,
        status=DataSource.Status.PUBLISHED,
        created_by=staff_user,
    )
    table = DataSourceStructure.objects.create(
        datasource=ds,
        kind=DataSourceStructure.Kind.TABLE,
        name="orders",
        display_name="Orders",
        created_by=staff_user,
    )
    field_amount = DataSourceField.objects.create(
        structure=table,
        name="amount",
        display_name="amount",
        data_type=DataSourceField.DataType.INTEGER,
        is_nullable=True,
        description="Total order amount",
        metadata={"native_type": "INTEGER"},
        created_by=staff_user,
    )
    field_legacy = DataSourceField.objects.create(
        structure=table,
        name="legacy_code",
        display_name="legacy_code",
        data_type=DataSourceField.DataType.STRING,
        status=DataSourceField.Status.MISSING_IN_SOURCE,
        is_missing_in_source=True,
        created_by=staff_user,
    )
    type_conflict = SchemaConflict.objects.create(
        structure=table,
        field_name="amount",
        conflict_type=SchemaConflict.ConflictType.TYPE_INCOMPATIBLE,
        status=SchemaConflict.Status.PENDING,
        catalog_value={"type": "INTEGER"},
        source_value={"type": "VARCHAR(50)"},
    )
    missing_conflict = SchemaConflict.objects.create(
        structure=table,
        field_name="legacy_code",
        conflict_type=SchemaConflict.ConflictType.FIELD_MISSING,
        status=SchemaConflict.Status.PENDING,
        catalog_value={"name": "legacy_code", "data_type": "STRING"},
        source_value=None,
    )
    resolved_conflict = SchemaConflict.objects.create(
        structure=table,
        field_name="amount",
        conflict_type=SchemaConflict.ConflictType.DDL_COMMENT_DIFF,
        status=SchemaConflict.Status.RESOLVED,
        resolution_strategy=SchemaConflict.ResolutionStrategy.KEEP_CATALOG,
        resolution_notes="Already resolved",
        resolved_by=staff_user,
    )
    return ds, table, field_amount, field_legacy, type_conflict, missing_conflict, resolved_conflict


@pytest.mark.django_db
class TestSchemaConflictsAuthorization:
    def test_anonymous_and_non_staff_denied(self, client, regular_user, conflict_setup):
        _, _, _, _, type_conflict, _, _ = conflict_setup
        urls = [
            reverse("panel_schema_conflicts"),
            reverse("panel_schema_conflict_resolve", kwargs={"pk": type_conflict.pk}),
        ]
        for url in urls:
            resp_anon = client.get(url)
            assert resp_anon.status_code == 403

        client.force_login(regular_user)
        for url in urls:
            resp_user = client.get(url)
            assert resp_user.status_code == 403


@pytest.mark.django_db
class TestSchemaConflictListAndResolve:
    def test_list_default_pending_and_filters(self, client, staff_user, conflict_setup):
        _, _, _, _, type_conflict, missing_conflict, resolved_conflict = conflict_setup
        client.force_login(staff_user)

        resp = client.get(reverse("panel_schema_conflicts"))
        assert resp.status_code == 200
        items = list(resp.context["page_obj"].object_list)
        assert type_conflict in items
        assert missing_conflict in items
        assert resolved_conflict not in items

        resp_resolved = client.get(reverse("panel_schema_conflicts"), {"status": "RESOLVED"})
        assert resp_resolved.status_code == 200
        resolved_items = list(resp_resolved.context["page_obj"].object_list)
        assert resolved_items == [resolved_conflict]

        resp_search = client.get(reverse("panel_schema_conflicts"), {"status": "ALL", "q": "legacy_code"})
        assert resp_search.status_code == 200
        assert list(resp_search.context["page_obj"].object_list) == [missing_conflict]

    def test_resolve_get_renders_three_way_comparison(self, client, staff_user, conflict_setup):
        _, _, _, _, type_conflict, _, _ = conflict_setup
        client.force_login(staff_user)

        resp = client.get(reverse("panel_schema_conflict_resolve", kwargs={"pk": type_conflict.pk}))
        assert resp.status_code == 200
        html = resp.content.decode("utf-8")
        assert "VARCHAR(50)" in html
        assert "INTEGER" in html
        assert "Total order amount" in html

    def test_resolve_accept_source_updates_field_and_conflict(self, client, staff_user, conflict_setup):
        _, _, field_amount, _, type_conflict, _, _ = conflict_setup
        client.force_login(staff_user)

        resp = client.post(
            reverse("panel_schema_conflict_resolve", kwargs={"pk": type_conflict.pk}),
            {
                "resolution_strategy": SchemaConflict.ResolutionStrategy.ACCEPT_SOURCE,
                "resolution_notes": "Confirmed type migration to VARCHAR(50)",
            },
        )
        assert resp.status_code == 302

        type_conflict.refresh_from_db()
        field_amount.refresh_from_db()
        assert type_conflict.status == SchemaConflict.Status.RESOLVED
        assert type_conflict.resolution_strategy == SchemaConflict.ResolutionStrategy.ACCEPT_SOURCE
        assert type_conflict.resolved_by == staff_user
        assert type_conflict.resolved_at is not None
        assert type_conflict.resolution_notes == "Confirmed type migration to VARCHAR(50)"
        assert field_amount.data_type == DataSourceField.DataType.STRING
        assert field_amount.metadata["native_type"] == "VARCHAR(50)"

    def test_resolve_keep_catalog_restores_missing_field(self, client, staff_user, conflict_setup):
        _, _, _, field_legacy, _, missing_conflict, _ = conflict_setup
        client.force_login(staff_user)

        resp = client.post(
            reverse("panel_schema_conflict_resolve", kwargs={"pk": missing_conflict.pk}),
            {
                "resolution_strategy": SchemaConflict.ResolutionStrategy.KEEP_CATALOG,
                "resolution_notes": "Temporary outage on replica, keep field active",
            },
        )
        assert resp.status_code == 302

        missing_conflict.refresh_from_db()
        field_legacy.refresh_from_db()
        assert missing_conflict.status == SchemaConflict.Status.RESOLVED
        assert field_legacy.status == DataSourceField.Status.ACTIVE
        assert field_legacy.is_missing_in_source is False

    def test_resolve_hybrid_merge_updates_custom_values(self, client, staff_user, conflict_setup):
        _, _, field_amount, _, type_conflict, _, _ = conflict_setup
        client.force_login(staff_user)

        resp = client.post(
            reverse("panel_schema_conflict_resolve", kwargs={"pk": type_conflict.pk}),
            {
                "resolution_strategy": SchemaConflict.ResolutionStrategy.HYBRID_MERGE,
                "hybrid_data_type": DataSourceField.DataType.FLOAT,
                "hybrid_is_nullable": "false",
                "hybrid_description": "Curated decimal amount",
                "resolution_notes": "Mapped to Float with curated description",
            },
        )
        assert resp.status_code == 302

        type_conflict.refresh_from_db()
        field_amount.refresh_from_db()
        assert type_conflict.status == SchemaConflict.Status.RESOLVED
        assert type_conflict.resolution_strategy == SchemaConflict.ResolutionStrategy.HYBRID_MERGE
        assert field_amount.data_type == DataSourceField.DataType.FLOAT
        assert field_amount.is_nullable is False
        assert field_amount.description == "Curated decimal amount"

    def test_resolve_ignore_marks_ignored(self, client, staff_user, conflict_setup):
        _, _, _, _, type_conflict, _, _ = conflict_setup
        client.force_login(staff_user)

        resp = client.post(
            reverse("panel_schema_conflict_resolve", kwargs={"pk": type_conflict.pk}),
            {
                "resolution_strategy": "IGNORE",
                "resolution_notes": "False positive from staging",
            },
        )
        assert resp.status_code == 302

        type_conflict.refresh_from_db()
        assert type_conflict.status == SchemaConflict.Status.IGNORED
        assert type_conflict.resolved_by == staff_user
        assert type_conflict.resolved_at is not None

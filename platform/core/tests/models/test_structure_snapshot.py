"""Tests unitarios de dominio para DataSourceStructureSnapshot, SchemaConflict y campos de deriva."""

import pytest
from django.contrib.auth import get_user_model

from core.models import (
    DataSource,
    DataSourceField,
    DataSourceStructure,
    DataSourceStructureSnapshot,
    DataSourceType,
    RLProbeNode,
    SchemaConflict,
)

User = get_user_model()


@pytest.fixture
def base_structure(db):
    owner = User.objects.create_user(username="snap_owner", password="Password123!")
    ds_type, _ = DataSourceType.objects.get_or_create(
        code="POSTGRES",
        defaults={"name": "PostgreSQL"},
    )
    ds = DataSource.objects.create(
        code="DS-SNAP-MODEL",
        name="Snapshot Model DS",
        data_source_type=ds_type,
        created_by=owner,
    )
    return DataSourceStructure.objects.create(
        datasource=ds,
        kind=DataSourceStructure.Kind.TABLE,
        name="fact_orders",
        display_name="fact_orders",
    )


@pytest.mark.django_db
class TestStructureSnapshotAndConflictModels:
    def test_field_and_structure_defaults(self, base_structure):
        assert base_structure.source_description == ""
        assert base_structure.is_dropped_in_source is False
        assert base_structure.dropped_at is None
        assert base_structure.current_version == "v1.0.0"

        field = DataSourceField.objects.create(
            structure=base_structure,
            name="order_id",
            data_type=DataSourceField.DataType.INTEGER,
        )
        assert field.source_description == ""
        assert field.is_missing_in_source is False
        assert field.missing_since is None
        assert field.status == DataSourceField.Status.ACTIVE

    def test_snapshot_creation_and_ordering(self, base_structure):
        probe = RLProbeNode.objects.create(
            code="probe-snap-1",
            name="Probe Snap 1",
            base_url="https://probe-snap-1.local",
            probe_id="probe-snap-1",
            status=RLProbeNode.Status.ACTIVE,
        )

        snap1 = DataSourceStructureSnapshot.objects.create(
            structure=base_structure,
            version_label="v1.0.0",
            change_type=DataSourceStructureSnapshot.ChangeType.INITIAL,
            row_count=1000,
            size_bytes=65536,
            field_count=5,
            delta_rows=0,
            delta_bytes=0,
            delta_fields=0,
            change_summary="Initial baseline",
            diff_details={"added": ["order_id"], "missing": [], "restored": [], "modified": []},
            probe_node=probe,
        )
        snap2 = DataSourceStructureSnapshot.objects.create(
            structure=base_structure,
            version_label="v1.1.0",
            change_type=DataSourceStructureSnapshot.ChangeType.MINOR_FEATURE,
            row_count=51000,
            size_bytes=2065536,
            field_count=6,
            delta_rows=50000,
            delta_bytes=2000000,
            delta_fields=1,
            change_summary="+1 col. añadidas, +50,000 filas",
            probe_node=probe,
        )

        snapshots = list(base_structure.snapshots.all())
        assert snapshots == [snap2, snap1]
        assert snapshots[0].delta_rows == 50000
        assert snapshots[0].delta_bytes == 2000000
        assert snapshots[0].probe_node == probe
        assert "fact_orders [v1.1.0]" in str(snap2)

    def test_schema_conflict_creation_and_resolution_fields(self, base_structure):
        steward = User.objects.create_user(username="steward_1", password="Password123!")
        conflict = SchemaConflict.objects.create(
            structure=base_structure,
            field_name="legacy_code",
            conflict_type=SchemaConflict.ConflictType.FIELD_MISSING,
            status=SchemaConflict.Status.PENDING,
            catalog_value={"name": "legacy_code", "data_type": "STRING"},
            source_value=None,
        )

        assert conflict.status == SchemaConflict.Status.PENDING
        assert conflict.resolved_by is None
        assert "fact_orders.legacy_code" in str(conflict)

        conflict.status = SchemaConflict.Status.RESOLVED
        conflict.resolution_strategy = SchemaConflict.ResolutionStrategy.KEEP_CATALOG
        conflict.resolution_notes = "Se conserva en catálogo por auditoría."
        conflict.resolved_by = steward
        conflict.save()

        conflict.refresh_from_db()
        assert conflict.status == SchemaConflict.Status.RESOLVED
        assert conflict.resolved_by == steward

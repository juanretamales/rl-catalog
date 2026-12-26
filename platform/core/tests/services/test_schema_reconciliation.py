"""Tests unitarios para SchemaDiffCalculator y SchemaReconciliationService."""

import pytest
from django.contrib.auth import get_user_model

from core.models import (
    Classification,
    ClassificationOption,
    DataSource,
    DataSourceField,
    DataSourceFieldClassification,
    DataSourceStructure,
    DataSourceStructureSnapshot,
    DataSourceType,
    SchemaConflict,
)
from core.services.schema import SchemaReconciliationService

User = get_user_model()


@pytest.fixture
def target_structure(db):
    owner = User.objects.create_user(username="recon_owner", password="Password123!")
    ds_type, _ = DataSourceType.objects.get_or_create(
        code="POSTGRES",
        defaults={"name": "PostgreSQL"},
    )
    ds = DataSource.objects.create(
        code="DS-RECON-TEST",
        name="Reconciliation DS",
        data_source_type=ds_type,
        created_by=owner,
    )
    return DataSourceStructure.objects.create(
        datasource=ds,
        kind=DataSourceStructure.Kind.TABLE,
        name="customers",
        display_name="customers",
    )


@pytest.mark.django_db
class TestSchemaReconciliationService:
    def test_initial_sync_and_minor_column_addition(self, target_structure):
        res_init = SchemaReconciliationService.reconcile(
            structure=target_structure,
            incoming_fields=[
                {
                    "name": "id",
                    "type": "BIGINT",
                    "nullable": False,
                    "is_pk": True,
                    "description": "PK tabla clientes",
                },
                {
                    "name": "email",
                    "type": "VARCHAR(255)",
                    "nullable": False,
                    "description": "Correo del cliente",
                },
            ],
            incoming_row_count=1000,
            incoming_size_bytes=102400,
        )

        target_structure.refresh_from_db()
        assert res_init["version"] == "v1.0.0"
        assert res_init["change_type"] == DataSourceStructureSnapshot.ChangeType.INITIAL
        assert res_init["added"] == 2
        assert target_structure.current_version == "v1.0.0"

        email_field = target_structure.fields.get(name="email")
        assert email_field.source_description == "Correo del cliente"
        assert email_field.description == ""

        # Adición de una columna nueva -> MINOR_FEATURE (v1.1.0)
        res_minor = SchemaReconciliationService.reconcile(
            structure=target_structure,
            incoming_fields=[
                {"name": "id", "type": "BIGINT", "nullable": False, "is_pk": True},
                {"name": "email", "type": "VARCHAR(255)", "nullable": False},
                {
                    "name": "phone",
                    "type": "VARCHAR(32)",
                    "nullable": True,
                    "description": "Teléfono contacto",
                },
            ],
            incoming_row_count=1500,
            incoming_size_bytes=153600,
        )

        target_structure.refresh_from_db()
        assert res_minor["version"] == "v1.1.0"
        assert res_minor["change_type"] == DataSourceStructureSnapshot.ChangeType.MINOR_FEATURE
        assert res_minor["added"] == 1
        assert target_structure.fields.filter(status=DataSourceField.Status.ACTIVE).count() == 3

    def test_missing_field_preserved_and_restored_with_governance(self, target_structure):
        SchemaReconciliationService.reconcile(
            structure=target_structure,
            incoming_fields=[
                {"name": "id", "type": "INTEGER", "nullable": False, "is_pk": True},
                {"name": "rut", "type": "VARCHAR(20)", "nullable": False},
            ],
            incoming_row_count=500,
            incoming_size_bytes=50000,
        )

        rut_field = target_structure.fields.get(name="rut")
        rut_field.description = "Identificador tributario nacional (PII)"
        rut_field.save(update_fields=["description"])

        cls_pii = Classification.objects.create(code="PII_TEST", name="Sensibilidad")
        opt_high = ClassificationOption.objects.create(
            classification=cls_pii,
            code="HIGH",
            name="Alta",
        )
        DataSourceFieldClassification.objects.create(
            field=rut_field,
            option=opt_high,
        )

        # Eliminación accidental en BD -> MISSING_IN_SOURCE + SchemaConflict + MAJOR_BREAKING
        res_missing = SchemaReconciliationService.reconcile(
            structure=target_structure,
            incoming_fields=[
                {"name": "id", "type": "INTEGER", "nullable": False, "is_pk": True},
            ],
            incoming_row_count=500,
            incoming_size_bytes=45000,
        )

        rut_field.refresh_from_db()
        assert res_missing["version"] == "v2.0.0"
        assert res_missing["change_type"] == DataSourceStructureSnapshot.ChangeType.MAJOR_BREAKING
        assert res_missing["missing"] == 1
        assert res_missing["conflicts_created"] == 1
        assert rut_field.status == DataSourceField.Status.MISSING_IN_SOURCE
        assert rut_field.is_missing_in_source is True
        assert rut_field.missing_since is not None
        assert SchemaConflict.objects.filter(
            structure=target_structure,
            field_name="rut",
            conflict_type=SchemaConflict.ConflictType.FIELD_MISSING,
            status=SchemaConflict.Status.PENDING,
        ).exists()

        # Reaparece la columna -> Restauración automática preservando descripción y clasificación
        res_restored = SchemaReconciliationService.reconcile(
            structure=target_structure,
            incoming_fields=[
                {"name": "id", "type": "INTEGER", "nullable": False, "is_pk": True},
                {"name": "rut", "type": "VARCHAR(20)", "nullable": False},
            ],
            incoming_row_count=500,
            incoming_size_bytes=50000,
        )

        rut_field.refresh_from_db()
        assert res_restored["version"] == "v2.1.0"
        assert res_restored["restored"] == 1
        assert rut_field.status == DataSourceField.Status.ACTIVE
        assert rut_field.is_missing_in_source is False
        assert rut_field.description == "Identificador tributario nacional (PII)"
        assert DataSourceFieldClassification.objects.filter(
            field=rut_field,
            option=opt_high,
        ).exists()
        assert SchemaConflict.objects.filter(
            structure=target_structure,
            field_name="rut",
            status=SchemaConflict.Status.RESOLVED,
        ).exists()

    def test_ddl_comment_change_preserves_business_description(self, target_structure):
        SchemaReconciliationService.reconcile(
            structure=target_structure,
            incoming_fields=[
                {
                    "name": "amount",
                    "type": "NUMERIC(12,2)",
                    "nullable": False,
                    "description": "Monto bruto DDL v1",
                },
            ],
            incoming_row_count=100,
            incoming_size_bytes=10000,
        )

        amount_field = target_structure.fields.get(name="amount")
        amount_field.description = "Monto neto facturado en CLP según regla financiera."
        amount_field.save(update_fields=["description"])

        res_patch = SchemaReconciliationService.reconcile(
            structure=target_structure,
            incoming_fields=[
                {
                    "name": "amount",
                    "type": "NUMERIC(12,2)",
                    "nullable": False,
                    "description": "Monto bruto DDL v2 actualizado por DBA",
                },
            ],
            incoming_row_count=100,
            incoming_size_bytes=10000,
        )

        amount_field.refresh_from_db()
        assert res_patch["version"] == "v1.0.1"
        assert res_patch["change_type"] == DataSourceStructureSnapshot.ChangeType.PATCH_METADATA
        assert res_patch["modified"] == 1
        assert amount_field.source_description == "Monto bruto DDL v2 actualizado por DBA"
        assert amount_field.description == "Monto neto facturado en CLP según regla financiera."

    def test_volumetry_delta_calculation_and_type_conflict(self, target_structure):
        SchemaReconciliationService.reconcile(
            structure=target_structure,
            incoming_fields=[
                {"name": "code", "type": "INTEGER", "nullable": True},
            ],
            incoming_row_count=10000,
            incoming_size_bytes=1000000,
        )

        res_delta = SchemaReconciliationService.reconcile(
            structure=target_structure,
            incoming_fields=[
                {"name": "code", "type": "VARCHAR(50)", "nullable": True},
            ],
            incoming_row_count=60000,
            incoming_size_bytes=2024000,
        )

        assert res_delta["delta_rows"] == 50000
        assert res_delta["delta_bytes"] == 1024000
        assert res_delta["version"] == "v2.0.0"
        assert res_delta["change_type"] == DataSourceStructureSnapshot.ChangeType.MAJOR_BREAKING
        assert res_delta["conflicts_created"] == 1
        assert SchemaConflict.objects.filter(
            structure=target_structure,
            field_name="code",
            conflict_type=SchemaConflict.ConflictType.TYPE_INCOMPATIBLE,
            status=SchemaConflict.Status.PENDING,
        ).exists()

    def test_dropped_table_marks_structure_deleted_and_creates_conflict(self, target_structure):
        SchemaReconciliationService.reconcile(
            structure=target_structure,
            incoming_fields=[{"name": "id", "type": "INTEGER", "nullable": False}],
            incoming_row_count=10,
            incoming_size_bytes=1024,
        )

        res_drop = SchemaReconciliationService.reconcile(
            structure=target_structure,
            incoming_fields=[],
            is_dropped_in_source=True,
        )

        target_structure.refresh_from_db()
        assert res_drop["status"] == "DROPPED_IN_SOURCE"
        assert target_structure.is_dropped_in_source is True
        assert target_structure.status == DataSourceStructure.Status.DELETED
        assert SchemaConflict.objects.filter(
            structure=target_structure,
            conflict_type=SchemaConflict.ConflictType.TABLE_DROPPED,
            status=SchemaConflict.Status.PENDING,
        ).exists()

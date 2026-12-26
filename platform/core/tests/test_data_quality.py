"""Tests for Fase 11: Data Quality & Métricas Operativas."""

from datetime import date

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from core.models import (
    Artifact,
    DataQualityMetric,
    DataSource,
    DataSourceField,
    DataSourceStructure,
    DataSourceType,
    VisibilityLevel,
)
from core.services.quality import (
    compute_quality_score_and_status,
    ingest_connector_statistics,
    record_quality_metric,
)

User = get_user_model()


def _create_datasource(code="dq-ds-01", user=None, visibility_code="PUBLIC"):
    if user is None:
        user = User.objects.create_user(username=f"owner_{code}", password="pw")
    ds_type, _ = DataSourceType.objects.get_or_create(
        code="POSTGRES",
        defaults={"name": "PostgreSQL"},
    )
    visibility, _ = VisibilityLevel.objects.get_or_create(
        code=visibility_code,
        defaults={"name": visibility_code.title()},
    )
    return DataSource.objects.create(
        code=code,
        name=f"DataSource {code}",
        data_source_type=ds_type,
        visibility_level=visibility,
        created_by=user,
    )


@pytest.mark.django_db
class TestDataQualityMetricModel:
    def test_clean_validates_percentages_and_duplicate_count(self):
        ds = _create_datasource("dq-val-01")

        valid = DataQualityMetric(
            datasource=ds,
            metric_date=date(2026, 12, 21),
            null_rate=0.0,
            duplicate_rate=100.0,
            quality_score=85.5,
            duplicate_count=0,
        )
        valid.full_clean()

        invalid_null = DataQualityMetric(
            datasource=ds,
            metric_date=date(2026, 12, 21),
            null_rate=101.5,
        )
        with pytest.raises(ValidationError) as exc:
            invalid_null.full_clean()
        assert "null_rate" in exc.value.message_dict

        invalid_dup_rate = DataQualityMetric(
            datasource=ds,
            metric_date=date(2026, 12, 21),
            duplicate_rate=-0.1,
        )
        with pytest.raises(ValidationError) as exc:
            invalid_dup_rate.full_clean()
        assert "duplicate_rate" in exc.value.message_dict

        invalid_score = DataQualityMetric(
            datasource=ds,
            metric_date=date(2026, 12, 21),
            quality_score=150.0,
        )
        with pytest.raises(ValidationError) as exc:
            invalid_score.full_clean()
        assert "quality_score" in exc.value.message_dict

        invalid_dup_count = DataQualityMetric(
            datasource=ds,
            metric_date=date(2026, 12, 21),
            duplicate_count=-5,
        )
        with pytest.raises(ValidationError) as exc:
            invalid_dup_count.full_clean()
        assert "duplicate_count" in exc.value.message_dict


@pytest.mark.django_db
class TestDataQualityService:
    def test_compute_quality_score_and_status(self):
        score_pass, status_pass = compute_quality_score_and_status(null_rate=2.0, duplicate_rate=1.0)
        assert score_pass == 97.0
        assert status_pass == DataQualityMetric.QualityStatus.PASS

        score_warn, status_warn = compute_quality_score_and_status(null_rate=15.0, duplicate_rate=5.0)
        assert score_warn == 80.0
        assert status_warn == DataQualityMetric.QualityStatus.WARN

        score_fail, status_fail = compute_quality_score_and_status(null_rate=35.0, duplicate_rate=10.0)
        assert score_fail == 55.0
        assert status_fail == DataQualityMetric.QualityStatus.FAIL

        default_score, default_status = compute_quality_score_and_status()
        assert default_score == 100.0
        assert default_status == DataQualityMetric.QualityStatus.PASS

    def test_record_quality_metric_with_structure_field_and_artifact(self):
        owner = User.objects.create_user(username="dq_owner_1", password="pw")
        ds = _create_datasource("dq-svc-01", user=owner)
        structure = DataSourceStructure.objects.create(
            datasource=ds,
            kind=DataSourceStructure.Kind.TABLE,
            name="customers",
            path="public.customers",
        )
        field = DataSourceField.objects.create(
            structure=structure,
            name="email",
            data_type=DataSourceField.DataType.STRING,
        )
        artifact = Artifact.objects.create(
            name="Customer ETL",
            description="Daily customer sync",
            owner=owner,
            created_by=owner,
            artifact_type=Artifact.ArtifactType.ETL,
        )

        metric = record_quality_metric(
            datasource=ds,
            structure=structure,
            field=field,
            artifact=artifact,
            metric_date=date(2026, 12, 21),
            null_rate=12.5,
            duplicate_count=4,
            duplicate_rate=2.5,
            row_count=160,
            size_bytes=4096,
            freshness_seconds=120,
            source_connector="postgres",
            details={"rule": "non_null_email"},
        )

        assert metric.datasource == ds
        assert metric.structure == structure
        assert metric.field == field
        assert metric.artifact == artifact
        assert metric.quality_score == 85.0
        assert metric.status == DataQualityMetric.QualityStatus.WARN
        assert metric.duplicate_count == 4

        # Updating same day/scope updates existing row idempotently
        updated = record_quality_metric(
            datasource=ds,
            structure=structure,
            field=field,
            artifact=artifact,
            metric_date=date(2026, 12, 21),
            null_rate=1.0,
            duplicate_count=0,
            duplicate_rate=0.0,
            row_count=200,
        )
        assert updated.id == metric.id
        assert updated.quality_score == 99.0
        assert updated.status == DataQualityMetric.QualityStatus.PASS
        assert DataQualityMetric.objects.count() == 1

    def test_ingest_connector_statistics_maps_structures(self):
        ds = _create_datasource("dq-ingest-01")
        schema_struct = DataSourceStructure.objects.create(
            datasource=ds,
            kind=DataSourceStructure.Kind.SCHEMA,
            name="analytics",
        )
        table_with_parent = DataSourceStructure.objects.create(
            datasource=ds,
            parent=schema_struct,
            kind=DataSourceStructure.Kind.TABLE,
            name="orders",
        )
        table_with_path = DataSourceStructure.objects.create(
            datasource=ds,
            kind=DataSourceStructure.Kind.TABLE,
            name="invoices",
            path="billing.invoices",
        )

        stats = [
            {"schema": "analytics", "table": "orders", "row_count": 1500, "size_bytes": 65536},
            {"schema": "billing", "table": "invoices", "row_count": 320, "size_bytes": 16384},
            {"schema": "public", "table": "unregistered_table", "row_count": 10, "size_bytes": 512},
        ]
        measured_at = timezone.now()
        metrics = ingest_connector_statistics(
            datasource=ds,
            statistics=stats,
            connector="postgres",
            measured_at=measured_at,
        )

        assert len(metrics) == 2
        by_struct_id = {m.structure_id: m for m in metrics}
        assert by_struct_id[table_with_parent.id].row_count == 1500
        assert by_struct_id[table_with_parent.id].size_bytes == 65536
        assert by_struct_id[table_with_parent.id].source_connector == "postgres"
        assert by_struct_id[table_with_path.id].row_count == 320
        assert by_struct_id[table_with_path.id].quality_score == 100.0
        assert by_struct_id[table_with_path.id].status == DataQualityMetric.QualityStatus.PASS


@pytest.mark.django_db
class TestDataQualityAPI:
    def test_api_list_create_retrieve_and_filter(self):
        admin = User.objects.create_superuser(username="dq_admin", password="pw", email="dq@example.com")
        ds_public = _create_datasource("dq-api-pub", user=admin, visibility_code="PUBLIC")
        ds_other = _create_datasource("dq-api-oth", user=admin, visibility_code="PUBLIC")
        structure = DataSourceStructure.objects.create(
            datasource=ds_public,
            kind=DataSourceStructure.Kind.TABLE,
            name="events",
        )

        record_quality_metric(
            datasource=ds_other,
            metric_date=date(2026, 12, 20),
            null_rate=40.0,
            duplicate_rate=5.0,
            source_connector="mysql",
        )

        client = APIClient()
        client.force_authenticate(user=admin)

        url = reverse("quality-metrics-list")
        create_resp = client.post(
            url,
            {
                "datasource": ds_public.id,
                "structure": structure.id,
                "metric_date": "2026-12-21",
                "null_rate": 5.0,
                "duplicate_count": 2,
                "duplicate_rate": 1.0,
                "row_count": 1000,
                "size_bytes": 20480,
                "source_connector": "postgres",
            },
            format="json",
        )
        assert create_resp.status_code == 201
        created_id = create_resp.data["id"]
        assert create_resp.data["quality_score"] == 94.0
        assert create_resp.data["status"] == "PASS"
        assert create_resp.data["structure_name"] == "events"

        list_resp = client.get(url, {"datasource": ds_public.code, "status": "pass"})
        assert list_resp.status_code == 200
        results = list_resp.data["results"] if "results" in list_resp.data else list_resp.data
        assert len(results) == 1
        assert results[0]["id"] == created_id

        detail_resp = client.get(reverse("quality-metrics-detail", args=[created_id]))
        assert detail_resp.status_code == 200
        assert detail_resp.data["datasource_code"] == ds_public.code

        bad_resp = client.post(
            url,
            {
                "datasource": ds_public.id,
                "metric_date": "2026-12-21",
                "null_rate": 120.0,
            },
            format="json",
        )
        assert bad_resp.status_code == 400


@pytest.mark.django_db
class TestDataQualityPanel:
    def test_panel_quality_dashboard_permissions_and_filters(self, client):
        regular = User.objects.create_user(username="dq_regular", password="pw")
        staff = User.objects.create_superuser(username="dq_staff", password="pw", email="staff@example.com")
        ds = _create_datasource("dq-panel-01", user=staff)
        structure = DataSourceStructure.objects.create(
            datasource=ds,
            kind=DataSourceStructure.Kind.TABLE,
            name="sales_daily",
        )

        record_quality_metric(
            datasource=ds,
            structure=structure,
            metric_date=date(2026, 12, 21),
            null_rate=15.0,
            duplicate_count=3,
            duplicate_rate=5.0,
            row_count=500,
            source_connector="postgres",
        )

        url = reverse("panel_quality")

        client.force_login(regular)
        resp_forbidden = client.get(url)
        assert resp_forbidden.status_code == 403

        client.force_login(staff)
        resp_ok = client.get(url, {"status": "WARN", "q": "sales_daily"})
        assert resp_ok.status_code == 200
        html = resp_ok.content.decode("utf-8")
        assert "sales_daily" in html
        assert "WARN" in html
        assert "80.00%" in html

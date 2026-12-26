"""Tests for Fase 10: Operational Health, Availability, Freshness & Historical Metrics."""

from datetime import date, timedelta
from io import StringIO
from unittest import mock

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from core.models import (
    DataSource,
    DataSourceHealthMetric,
    DataSourceProbeLink,
    DataSourceType,
    RLProbeNode,
    VisibilityLevel,
)
from core.services.observability import (
    calculate_freshness_status,
    sync_all_linked_datasources,
    sync_datasource_health,
)
from core.utils.probe_client import ProbeClient, ProbeClientError

User = get_user_model()


def _create_probe_node(code="obs-probe-01"):
    node = RLProbeNode.objects.create(
        code=code,
        name=f"Probe {code}",
        base_url="http://localhost:8080",
        probe_id=f"id-{code}",
        key_id=f"key-{code}",
        status=RLProbeNode.Status.ACTIVE,
    )
    secrets = dict(getattr(settings, "RL_PROBE_SECRETS", {}))
    secrets[node.probe_id] = "test-secret-observability"
    settings.RL_PROBE_SECRETS = secrets
    return node


def _create_datasource(code="obs-ds-01", user=None, visibility=None):
    if user is None:
        user = User.objects.create_user(username=f"owner_{code}", password="pw")
    ds_type, _ = DataSourceType.objects.get_or_create(
        code="POSTGRES",
        defaults={"name": "PostgreSQL"},
    )
    if visibility is None:
        visibility, _ = VisibilityLevel.objects.get_or_create(
            code="PUBLIC",
            defaults={"name": "Public"},
        )
    return DataSource.objects.create(
        code=code,
        name=f"DataSource {code}",
        data_source_type=ds_type,
        visibility_level=visibility,
        created_by=user,
    )


@pytest.mark.django_db
class TestProbeClientTargetMetrics:
    @mock.patch("core.utils.probe_client.requests.get")
    def test_get_target_metrics_success_with_date(self, mock_get):
        node = _create_probe_node("probe-metrics-1")
        mock_resp = mock.Mock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "target": "pg-prod",
            "date": "20261221",
            "uptime_percentage": 99.5,
            "total_samples": 20,
            "avg_latency_ms": 14.2,
            "is_up": True,
        }
        mock_get.return_value = mock_resp

        client = ProbeClient(node.code)
        result = client.get_target_metrics(target="pg-prod", date="20261221")

        assert result["uptime_percentage"] == 99.5
        mock_get.assert_called_once()
        called_url = mock_get.call_args.args[0]
        assert called_url == "http://localhost:8080/v1/targets/pg-prod/metrics?date=20261221"

    def test_get_target_metrics_rejects_invalid_target_or_date(self):
        node = _create_probe_node("probe-metrics-invalid")
        client = ProbeClient(node.code)

        with pytest.raises(ProbeClientError):
            client.get_target_metrics(target="../etc/passwd")

        with pytest.raises(ProbeClientError):
            client.get_target_metrics(target="pg-prod", date="2026-12-21")


@pytest.mark.django_db
class TestHealthSyncAndFreshness:
    def test_calculate_freshness_status(self):
        now = timezone.now()
        assert calculate_freshness_status(None, now=now) == DataSourceHealthMetric.FreshnessStatus.UNKNOWN
        assert (
            calculate_freshness_status(now - timedelta(hours=2), now=now)
            == DataSourceHealthMetric.FreshnessStatus.FRESH
        )
        assert (
            calculate_freshness_status(now - timedelta(hours=24), now=now)
            == DataSourceHealthMetric.FreshnessStatus.FRESH
        )
        assert (
            calculate_freshness_status(now - timedelta(hours=25), now=now)
            == DataSourceHealthMetric.FreshnessStatus.STALE
        )

    def test_sync_datasource_health_from_samples_and_upsert(self):
        now = timezone.now()
        node = _create_probe_node("probe-sync-1")
        ds = _create_datasource("ds-sync-1")
        link = DataSourceProbeLink.objects.create(
            datasource=ds,
            probe_node=node,
            probe_target="pg-analytics",
            last_synced_at=now - timedelta(hours=3),
        )

        mock_client = mock.Mock()
        mock_client.get_target_metrics.return_value = {
            "target": "pg-analytics",
            "date": "20261221",
            "samples": [
                {"is_up": True, "latency_ms": 10.0},
                {"is_up": False, "latency_ms": 30.0},
                {"is_up": True, "latency_ms": 20.0},
                {"is_up": True, "latency_ms": 20.0},
            ],
        }

        metric = sync_datasource_health(link, date_str="20261221", client=mock_client)

        assert metric.datasource == ds
        assert metric.probe_node == node
        assert metric.target_id == "pg-analytics"
        assert metric.metric_date == date(2026, 12, 21)
        assert metric.total_samples == 4
        assert metric.uptime_percentage == 75.0
        assert metric.avg_latency_ms == 20.0
        assert metric.is_up is True
        assert metric.freshness_status == DataSourceHealthMetric.FreshnessStatus.FRESH
        assert metric.samples_summary["up_samples"] == 3
        assert metric.samples_summary["down_samples"] == 1

        node.refresh_from_db()
        assert node.last_seen_at is not None

        # Upsert for same date with STALE link
        link.last_synced_at = now - timedelta(hours=30)
        link.save(update_fields=["last_synced_at"])
        mock_client.get_target_metrics.return_value = {
            "uptime_percentage": 100.0,
            "total_samples": 10,
            "avg_latency_ms": 8.5,
            "is_up": True,
        }
        updated_metric = sync_datasource_health(link, date_str="20261221", client=mock_client)
        assert updated_metric.pk == metric.pk
        assert updated_metric.freshness_status == DataSourceHealthMetric.FreshnessStatus.STALE
        assert updated_metric.avg_latency_ms == 8.5
        assert DataSourceHealthMetric.objects.count() == 1

    @mock.patch("core.services.observability.health_sync.ProbeClient")
    def test_sync_all_linked_datasources_and_management_command(self, mock_client_cls):
        node = _create_probe_node("probe-batch-1")
        ds = _create_datasource("ds-batch-1")
        DataSourceProbeLink.objects.create(
            datasource=ds,
            probe_node=node,
            probe_target="mysql-erp",
            is_health_check_enabled=True,
            sync_status=DataSourceProbeLink.SyncStatus.ACTIVE,
        )

        mock_instance = mock_client_cls.return_value
        mock_instance.get_target_metrics.return_value = {
            "uptime_percentage": 98.0,
            "total_samples": 50,
            "avg_latency_ms": 12.0,
            "is_up": True,
        }

        summary = sync_all_linked_datasources(date_str="20261221")
        assert summary["total"] == 1
        assert summary["synced"] == 1
        assert summary["errors"] == []

        out = StringIO()
        call_command("sync_probe_health", "--date", "20261221", stdout=out)
        assert "1/1 synced" in out.getvalue()


@pytest.mark.django_db
class TestObservabilityAPIAndPanel:
    def test_api_observability_health_list_filter_and_readonly(self):
        staff_user = User.objects.create_user(
            username="obs_staff",
            password="pw",
            is_staff=True,
            is_superuser=True,
        )
        node = _create_probe_node("probe-api-1")
        ds1 = _create_datasource("ds-api-1", user=staff_user)
        ds2 = _create_datasource("ds-api-2", user=staff_user)

        DataSourceHealthMetric.objects.create(
            datasource=ds1,
            probe_node=node,
            target_id="target-1",
            metric_date=date(2026, 12, 21),
            uptime_percentage=99.9,
            total_samples=100,
            avg_latency_ms=11.5,
            is_up=True,
            freshness_status=DataSourceHealthMetric.FreshnessStatus.FRESH,
        )
        DataSourceHealthMetric.objects.create(
            datasource=ds2,
            probe_node=node,
            target_id="target-2",
            metric_date=date(2026, 12, 20),
            uptime_percentage=50.0,
            total_samples=10,
            avg_latency_ms=120.0,
            is_up=False,
            freshness_status=DataSourceHealthMetric.FreshnessStatus.STALE,
        )

        api_client = APIClient()
        api_client.force_authenticate(user=staff_user)

        url = reverse("observability-health-list")
        resp = api_client.get(url)
        assert resp.status_code == 200
        payload = resp.json()
        results = payload["results"] if isinstance(payload, dict) and "results" in payload else payload
        assert len(results) == 2

        resp_filtered = api_client.get(url, {"freshness_status": "FRESH", "is_up": "true"})
        assert resp_filtered.status_code == 200
        filtered_payload = resp_filtered.json()
        filtered_results = (
            filtered_payload["results"]
            if isinstance(filtered_payload, dict) and "results" in filtered_payload
            else filtered_payload
        )
        assert len(filtered_results) == 1
        assert filtered_results[0]["datasource_code"] == "ds-api-1"

        # ReadOnly enforcement
        post_resp = api_client.post(url, {"target_id": "x"})
        assert post_resp.status_code == 405

    def test_panel_observability_dashboard_view(self, client):
        regular_user = User.objects.create_user(username="obs_regular", password="pw")
        staff_user = User.objects.create_user(
            username="obs_admin",
            password="pw",
            is_staff=True,
        )
        node = _create_probe_node("probe-panel-1")
        ds = _create_datasource("ds-panel-1", user=staff_user)
        DataSourceHealthMetric.objects.create(
            datasource=ds,
            probe_node=node,
            target_id="target-panel",
            metric_date=date(2026, 12, 21),
            uptime_percentage=97.5,
            total_samples=40,
            avg_latency_ms=18.3,
            is_up=True,
            freshness_status=DataSourceHealthMetric.FreshnessStatus.FRESH,
            last_checked_at=timezone.now(),
        )

        url = reverse("panel_observability")

        client.force_login(regular_user)
        resp_forbidden = client.get(url)
        assert resp_forbidden.status_code == 403

        client.force_login(staff_user)
        resp_ok = client.get(url)
        assert resp_ok.status_code == 200
        content = resp_ok.content.decode("utf-8")
        assert "Observabilidad y Salud Operativa" in content
        assert "ds-panel-1" in content
        assert "97.50%" in content

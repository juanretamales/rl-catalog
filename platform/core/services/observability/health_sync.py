"""
Servicio de sincronización de métricas operativas y frescura desde RL Probe.

Capa: core.services.observability.health_sync
Propósito: Consultar métricas de disponibilidad y latencia por target en nodos RL Probe,
calcular el estado de frescura según `last_synced_at`, y persistir históricos diarios
en `DataSourceHealthMetric`.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from django.utils import timezone
from django.utils.dateparse import parse_datetime

from core.models import DataSourceHealthMetric, DataSourceProbeLink, RLProbeNode
from core.utils.probe_client import ProbeClient, ProbeClientError, validate_probe_date


FRESHNESS_THRESHOLD = timedelta(hours=24)


def calculate_freshness_status(
    last_synced_at: datetime | None,
    now: datetime | None = None,
) -> str:
    """Calcula el estado de frescura (FRESH <= 24h, STALE > 24h, UNKNOWN si None)."""
    if last_synced_at is None:
        return DataSourceHealthMetric.FreshnessStatus.UNKNOWN

    reference_now = now or timezone.now()
    if timezone.is_naive(last_synced_at):
        last_synced_at = timezone.make_aware(last_synced_at, timezone.get_current_timezone())
    if timezone.is_naive(reference_now):
        reference_now = timezone.make_aware(reference_now, timezone.get_current_timezone())

    age = reference_now - last_synced_at
    if age <= FRESHNESS_THRESHOLD:
        return DataSourceHealthMetric.FreshnessStatus.FRESH
    return DataSourceHealthMetric.FreshnessStatus.STALE


def _resolve_metric_date(date_str: str | None) -> date:
    safe_date = validate_probe_date(date_str)
    if safe_date:
        return datetime.strptime(safe_date, "%Y%m%d").date()
    return timezone.localdate()


def _is_sample_up(sample: dict[str, Any]) -> bool:
    if "is_up" in sample:
        return bool(sample["is_up"])
    if "up" in sample:
        return bool(sample["up"])
    status_val = str(sample.get("status", "")).strip().lower()
    return status_val in {"up", "ok", "healthy", "true", "1"}


def _parse_checked_at(raw_value: Any, fallback: datetime) -> datetime:
    if isinstance(raw_value, datetime):
        return raw_value if not timezone.is_naive(raw_value) else timezone.make_aware(raw_value)
    if isinstance(raw_value, str) and raw_value.strip():
        parsed = parse_datetime(raw_value.strip())
        if parsed is not None:
            return parsed if not timezone.is_naive(parsed) else timezone.make_aware(parsed)
    return fallback


def _extract_metrics_fields(payload: dict[str, Any], metric_date: date, now: datetime) -> dict[str, Any]:
    samples = payload.get("samples") if isinstance(payload.get("samples"), list) else []
    dict_samples = [s for s in samples if isinstance(s, dict)]

    total_samples = payload.get("total_samples")
    if total_samples is None:
        total_samples = len(dict_samples)
    total_samples = int(total_samples)

    up_samples = sum(1 for s in dict_samples if _is_sample_up(s))

    if payload.get("uptime_percentage") is not None:
        uptime_percentage = float(payload["uptime_percentage"])
    elif dict_samples:
        uptime_percentage = (up_samples / len(dict_samples)) * 100.0
    else:
        uptime_percentage = 0.0

    if payload.get("avg_latency_ms") is not None:
        avg_latency_ms = float(payload["avg_latency_ms"])
    else:
        latencies = [
            float(s["latency_ms"])
            for s in dict_samples
            if isinstance(s.get("latency_ms"), (int, float))
        ]
        avg_latency_ms = (sum(latencies) / len(latencies)) if latencies else 0.0

    if payload.get("is_up") is not None:
        is_up = bool(payload["is_up"])
    elif dict_samples:
        is_up = _is_sample_up(dict_samples[-1])
    else:
        is_up = uptime_percentage > 0.0

    last_checked_at = _parse_checked_at(payload.get("last_checked_at"), now)

    raw_summary = payload.get("samples_summary")
    if isinstance(raw_summary, dict):
        samples_summary = raw_summary
    else:
        samples_summary = {
            "total_samples": total_samples,
            "up_samples": up_samples if dict_samples else (total_samples if is_up else 0),
            "down_samples": (
                len(dict_samples) - up_samples
                if dict_samples
                else (0 if is_up else total_samples)
            ),
            "date": payload.get("date") or metric_date.strftime("%Y%m%d"),
        }

    return {
        "uptime_percentage": round(uptime_percentage, 2),
        "total_samples": total_samples,
        "avg_latency_ms": round(avg_latency_ms, 2),
        "is_up": is_up,
        "last_checked_at": last_checked_at,
        "samples_summary": samples_summary,
    }


def sync_datasource_health(
    link: DataSourceProbeLink,
    date_str: str | None = None,
    client: ProbeClient | None = None,
) -> DataSourceHealthMetric:
    """
    Sincroniza las métricas operativas de un DataSourceProbeLink desde su nodo Probe
    y realiza upsert en `DataSourceHealthMetric` para la fecha indicada (por defecto hoy).
    """
    metric_date = _resolve_metric_date(date_str)
    probe_client = client or ProbeClient(link.probe_node.code)
    payload = probe_client.get_target_metrics(target=link.probe_target, date=date_str)
    if not isinstance(payload, dict):
        raise ProbeClientError("Respuesta inválida desde /v1/targets/{target}/metrics: se esperaba un objeto JSON.")

    now = timezone.now()
    extracted = _extract_metrics_fields(payload, metric_date, now)
    freshness_status = calculate_freshness_status(link.last_synced_at, now=now)

    metric, _ = DataSourceHealthMetric.objects.update_or_create(
        datasource=link.datasource,
        metric_date=metric_date,
        defaults={
            "probe_node": link.probe_node,
            "target_id": link.probe_target,
            "uptime_percentage": extracted["uptime_percentage"],
            "total_samples": extracted["total_samples"],
            "avg_latency_ms": extracted["avg_latency_ms"],
            "is_up": extracted["is_up"],
            "freshness_status": freshness_status,
            "last_checked_at": extracted["last_checked_at"],
            "samples_summary": extracted["samples_summary"],
        },
    )

    link.probe_node.last_seen_at = now
    link.probe_node.save(update_fields=["last_seen_at"])

    return metric


def sync_all_linked_datasources(date_str: str | None = None) -> dict[str, Any]:
    """
    Sincroniza métricas de salud para todos los DataSourceProbeLink activos con
    health check habilitado y nodo Probe activo.
    """
    links = (
        DataSourceProbeLink.objects.select_related("datasource", "probe_node")
        .filter(
            is_health_check_enabled=True,
            sync_status=DataSourceProbeLink.SyncStatus.ACTIVE,
            probe_node__status=RLProbeNode.Status.ACTIVE,
        )
        .order_by("datasource__name")
    )

    clients_by_code: dict[str, ProbeClient] = {}
    synced = 0
    errors: list[dict[str, str]] = []
    total = 0

    for link in links:
        total += 1
        node_code = link.probe_node.code
        try:
            if node_code not in clients_by_code:
                clients_by_code[node_code] = ProbeClient(node_code)
            sync_datasource_health(link, date_str=date_str, client=clients_by_code[node_code])
            synced += 1
        except Exception as exc:
            errors.append(
                {
                    "datasource": link.datasource.code,
                    "target": link.probe_target,
                    "probe_node": node_code,
                    "error": str(exc),
                }
            )

    return {
        "total": total,
        "synced": synced,
        "errors": errors,
    }

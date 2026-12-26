"""
Vistas de Observabilidad Operativa, Disponibilidad y Frescura (Panel).

Capa: panel.views.observability_views
Propósito: Presentar el tablero operativo de métricas diarias de salud (`DataSourceHealthMetric`),
disponibilidad (uptime), latencia y frescura de sincronización de los DataSources vinculados.
"""

from __future__ import annotations

from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.shortcuts import render

from core.models import DataSourceHealthMetric
from core.utils.panel_permissions import can_access_panel


def observability_dashboard_view(request):
    """Tablero operativo de salud, disponibilidad y frescura de DataSources."""
    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html", status=403)

    q = (request.GET.get("q") or "").strip()
    freshness = (request.GET.get("freshness") or "").strip().upper()
    status_filter = (request.GET.get("status") or "").strip().lower()
    metric_date = (request.GET.get("metric_date") or "").strip()
    page_number = request.GET.get("page", 1)

    qs = DataSourceHealthMetric.objects.select_related(
        "datasource",
        "probe_node",
    ).order_by("-metric_date", "datasource__name")

    if q:
        qs = qs.filter(
            Q(datasource__name__icontains=q)
            | Q(datasource__code__icontains=q)
            | Q(target_id__icontains=q)
            | Q(probe_node__code__icontains=q)
        )

    valid_freshness = {
        DataSourceHealthMetric.FreshnessStatus.FRESH,
        DataSourceHealthMetric.FreshnessStatus.STALE,
        DataSourceHealthMetric.FreshnessStatus.UNKNOWN,
    }
    if freshness in valid_freshness:
        qs = qs.filter(freshness_status=freshness)

    if status_filter == "up":
        qs = qs.filter(is_up=True)
    elif status_filter == "down":
        qs = qs.filter(is_up=False)

    if metric_date:
        qs = qs.filter(metric_date=metric_date)

    aggregates = qs.aggregate(
        total_records=Count("id"),
        up_count=Count("id", filter=Q(is_up=True)),
        down_count=Count("id", filter=Q(is_up=False)),
        fresh_count=Count(
            "id",
            filter=Q(freshness_status=DataSourceHealthMetric.FreshnessStatus.FRESH),
        ),
        stale_count=Count(
            "id",
            filter=Q(freshness_status=DataSourceHealthMetric.FreshnessStatus.STALE),
        ),
        avg_uptime=Avg("uptime_percentage"),
        avg_latency=Avg("avg_latency_ms"),
    )

    paginator = Paginator(qs, 20)
    metrics_page = paginator.get_page(page_number)

    context = {
        "metrics": metrics_page,
        "aggregates": {
            "total_records": aggregates["total_records"] or 0,
            "up_count": aggregates["up_count"] or 0,
            "down_count": aggregates["down_count"] or 0,
            "fresh_count": aggregates["fresh_count"] or 0,
            "stale_count": aggregates["stale_count"] or 0,
            "avg_uptime": round(aggregates["avg_uptime"] or 0.0, 2),
            "avg_latency": round(aggregates["avg_latency"] or 0.0, 2),
        },
        "q": q,
        "freshness": freshness,
        "status_filter": status_filter,
        "metric_date": metric_date,
        "freshness_choices": DataSourceHealthMetric.FreshnessStatus.choices,
    }
    return render(request, "panel/observability/dashboard.html", context)

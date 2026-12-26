"""
Vistas de Calidad de Datos y Métricas Operativas (Panel).

Capa: panel.views.quality_views
Propósito: Presentar el tablero de calidad de datos (`DataQualityMetric`) con
resumen de puntajes, tasas de nulos/duplicados, volumetría y estado (PASS/WARN/FAIL)
asociados a DataSources, estructuras técnicas, campos y artefactos.
"""

from __future__ import annotations

from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q, Sum
from django.shortcuts import render

from core.models import DataQualityMetric
from core.utils.panel_permissions import can_access_panel


def quality_dashboard_view(request):
    """Tablero operativo de calidad de datos y métricas por activo/estructura."""
    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html", status=403)

    q = (request.GET.get("q") or "").strip()
    status_filter = (request.GET.get("status") or "").strip().upper()
    metric_date = (request.GET.get("metric_date") or "").strip()
    page_number = request.GET.get("page", 1)

    qs = DataQualityMetric.objects.select_related(
        "datasource",
        "structure",
        "field",
        "artifact",
    ).order_by("-metric_date", "-measured_at", "datasource__name")

    if q:
        qs = qs.filter(
            Q(datasource__name__icontains=q)
            | Q(datasource__code__icontains=q)
            | Q(structure__name__icontains=q)
            | Q(field__name__icontains=q)
            | Q(artifact__name__icontains=q)
            | Q(source_connector__icontains=q)
        )

    valid_statuses = {
        DataQualityMetric.QualityStatus.PASS,
        DataQualityMetric.QualityStatus.WARN,
        DataQualityMetric.QualityStatus.FAIL,
    }
    if status_filter in valid_statuses:
        qs = qs.filter(status=status_filter)

    if metric_date:
        qs = qs.filter(metric_date=metric_date)

    aggregates = qs.aggregate(
        total_records=Count("id"),
        pass_count=Count(
            "id",
            filter=Q(status=DataQualityMetric.QualityStatus.PASS),
        ),
        warn_count=Count(
            "id",
            filter=Q(status=DataQualityMetric.QualityStatus.WARN),
        ),
        fail_count=Count(
            "id",
            filter=Q(status=DataQualityMetric.QualityStatus.FAIL),
        ),
        avg_quality_score=Avg("quality_score"),
        avg_null_rate=Avg("null_rate"),
        avg_duplicate_rate=Avg("duplicate_rate"),
        total_duplicates=Sum("duplicate_count"),
    )

    paginator = Paginator(qs, 20)
    metrics_page = paginator.get_page(page_number)

    context = {
        "metrics": metrics_page,
        "aggregates": {
            "total_records": aggregates["total_records"] or 0,
            "pass_count": aggregates["pass_count"] or 0,
            "warn_count": aggregates["warn_count"] or 0,
            "fail_count": aggregates["fail_count"] or 0,
            "avg_quality_score": round(aggregates["avg_quality_score"] or 0.0, 2),
            "avg_null_rate": round(aggregates["avg_null_rate"] or 0.0, 2),
            "avg_duplicate_rate": round(aggregates["avg_duplicate_rate"] or 0.0, 2),
            "total_duplicates": aggregates["total_duplicates"] or 0,
        },
        "q": q,
        "status_filter": status_filter,
        "metric_date": metric_date,
        "status_choices": DataQualityMetric.QualityStatus.choices,
    }
    return render(request, "panel/quality/dashboard.html", context)

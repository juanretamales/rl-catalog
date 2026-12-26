"""
Servicios de dominio para métricas de Calidad de Datos (Data Quality).

Capa: core.services.quality.quality_service
Propósito: Centralizar el cálculo determinístico de puntajes y estados de calidad,
el registro/actualización idempotente de `DataQualityMetric`, y la ingesta de
estadísticas operativas reportadas por conectores (`DiscoverStatistics`).
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Iterable

from django.db import transaction
from django.utils import timezone

from core.models import (
    Artifact,
    DataQualityMetric,
    DataSource,
    DataSourceField,
    DataSourceStructure,
)


def compute_quality_score_and_status(
    null_rate: float | None = None,
    duplicate_rate: float | None = None,
) -> tuple[float, str]:
    """
    Calcula de forma determinística el puntaje de calidad (0.0..100.0)
    y su estado (`PASS`, `WARN`, `FAIL`) a partir de tasas de nulos y duplicados.
    """
    null_penalty = float(null_rate) if null_rate is not None else 0.0
    dup_penalty = float(duplicate_rate) if duplicate_rate is not None else 0.0
    raw_score = 100.0 - (null_penalty + dup_penalty)
    score = round(max(0.0, min(100.0, raw_score)), 2)

    if score >= 90.0:
        status = DataQualityMetric.QualityStatus.PASS
    elif score >= 70.0:
        status = DataQualityMetric.QualityStatus.WARN
    else:
        status = DataQualityMetric.QualityStatus.FAIL

    return score, str(status)


@transaction.atomic
def record_quality_metric(
    *,
    datasource: DataSource,
    structure: DataSourceStructure | None = None,
    field: DataSourceField | None = None,
    artifact: Artifact | None = None,
    metric_date: date | None = None,
    null_rate: float | None = None,
    duplicate_count: int = 0,
    duplicate_rate: float | None = None,
    row_count: int | None = None,
    size_bytes: int | None = None,
    freshness_seconds: int | None = None,
    quality_score: float | None = None,
    status: str | None = None,
    source_connector: str = "",
    details: dict[str, Any] | None = None,
    measured_at: datetime | None = None,
) -> DataQualityMetric:
    """
    Crea o actualiza una métrica de calidad de datos (`DataQualityMetric`)
    para la combinación `(datasource, structure, field, artifact, metric_date)`.
    """
    effective_measured_at = measured_at or timezone.now()
    effective_date = metric_date or effective_measured_at.date()

    computed_score, computed_status = compute_quality_score_and_status(
        null_rate=null_rate,
        duplicate_rate=duplicate_rate,
    )
    effective_score = quality_score if quality_score is not None else computed_score
    effective_status = status if status is not None else computed_status

    defaults = {
        "null_rate": null_rate,
        "duplicate_count": duplicate_count,
        "duplicate_rate": duplicate_rate,
        "row_count": row_count,
        "size_bytes": size_bytes,
        "freshness_seconds": freshness_seconds,
        "quality_score": effective_score,
        "status": effective_status,
        "source_connector": source_connector or "",
        "details": details if details is not None else {},
        "measured_at": effective_measured_at,
    }

    existing = (
        DataQualityMetric.objects.filter(
            datasource=datasource,
            structure=structure,
            field=field,
            artifact=artifact,
            metric_date=effective_date,
        )
        .order_by("-measured_at")
        .first()
    )

    if existing is not None:
        for attr, val in defaults.items():
            setattr(existing, attr, val)
        existing.full_clean()
        existing.save()
        return existing

    metric = DataQualityMetric(
        datasource=datasource,
        structure=structure,
        field=field,
        artifact=artifact,
        metric_date=effective_date,
        **defaults,
    )
    metric.full_clean()
    metric.save()
    return metric


def _extract_stat_value(item: Any, key: str, default: Any = None) -> Any:
    if isinstance(item, dict):
        return item.get(key, default)
    return getattr(item, key, default)


def _build_structure_lookup(
    datasource: DataSource,
) -> tuple[
    dict[tuple[str, str], DataSourceStructure],
    dict[str, DataSourceStructure],
    dict[str, DataSourceStructure],
]:
    by_schema_table: dict[tuple[str, str], DataSourceStructure] = {}
    by_path: dict[str, DataSourceStructure] = {}
    by_name: dict[str, DataSourceStructure] = {}

    structures = DataSourceStructure.objects.filter(datasource=datasource).select_related("parent")
    for structure in structures:
        name_key = (structure.name or "").strip().lower()
        if structure.path:
            by_path[structure.path.strip().lower()] = structure
        if structure.parent_id and structure.parent.name:
            by_schema_table[(structure.parent.name.strip().lower(), name_key)] = structure
        elif isinstance(structure.metadata, dict) and structure.metadata.get("schema"):
            schema_key = str(structure.metadata["schema"]).strip().lower()
            by_schema_table[(schema_key, name_key)] = structure
        if name_key and name_key not in by_name:
            by_name[name_key] = structure

    return by_schema_table, by_path, by_name


def _match_structure(
    schema: str,
    table: str,
    by_schema_table: dict[tuple[str, str], DataSourceStructure],
    by_path: dict[str, DataSourceStructure],
    by_name: dict[str, DataSourceStructure],
) -> DataSourceStructure | None:
    schema_key = schema.strip().lower()
    table_key = table.strip().lower()
    if not table_key:
        return None

    if schema_key:
        if (schema_key, table_key) in by_schema_table:
            return by_schema_table[(schema_key, table_key)]
        dotted = f"{schema_key}.{table_key}"
        if dotted in by_path:
            return by_path[dotted]

    if table_key in by_path:
        return by_path[table_key]

    return by_name.get(table_key)


@transaction.atomic
def ingest_connector_statistics(
    datasource: DataSource,
    statistics: Iterable[Any],
    connector: str = "",
    measured_at: datetime | None = None,
) -> list[DataQualityMetric]:
    """
    Mapea ítems `DiscoverStatistics` (`schema`, `table`, `row_count`, `size_bytes`)
    hacia las `DataSourceStructure` correspondientes del `DataSource` y registra
    sus entradas `DataQualityMetric`.
    """
    effective_measured_at = measured_at or timezone.now()
    by_schema_table, by_path, by_name = _build_structure_lookup(datasource)
    recorded: list[DataQualityMetric] = []

    for item in statistics or []:
        schema = str(_extract_stat_value(item, "schema", "") or "")
        table = str(_extract_stat_value(item, "table", "") or "")
        row_count = _extract_stat_value(item, "row_count", None)
        size_bytes = _extract_stat_value(item, "size_bytes", None)

        structure = _match_structure(
            schema=schema,
            table=table,
            by_schema_table=by_schema_table,
            by_path=by_path,
            by_name=by_name,
        )
        if structure is None:
            continue

        metric = record_quality_metric(
            datasource=datasource,
            structure=structure,
            metric_date=effective_measured_at.date(),
            row_count=row_count,
            size_bytes=size_bytes,
            source_connector=connector,
            details={"schema": schema, "table": table},
            measured_at=effective_measured_at,
        )
        recorded.append(metric)

    return recorded

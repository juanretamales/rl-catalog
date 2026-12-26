"""
Módulo del modelo DataQualityMetric.

Capa: core.models.dataQualityMetric
Propósito: Almacenar métricas operativas de calidad de datos (completitud, unicidad,
volumetría, frescura y puntaje consolidado) asociadas a DataSources, estructuras técnicas,
campos y/o artefactos de procesamiento.
"""

from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class DataQualityMetric(models.Model):
    """
    ES:
    Registro de métrica operativa y de calidad de datos para un DataSource,
    opcionalmente acotado a una estructura técnica, campo específico o artefacto
    operativo que produjo/midió el resultado.

    Propósito en el Dominio:
        Centraliza indicadores observables de calidad (tasa de nulos, duplicados,
        conteo de filas, tamaño en bytes, frescura y puntaje de calidad) para
        habilitar trazabilidad histórica, gobierno basado en evidencia y tableros
        operativos sin acoplarse a un único motor de perfilamiento.

    EN:
    Data quality and operational metric record for a DataSource, optionally scoped
    to a DataSourceStructure, DataSourceField, and/or Artifact.
    """

    class QualityStatus(models.TextChoices):
        """Estado de evaluación de calidad del activo o componente."""

        PASS = "PASS", "Aprobado (PASS)"
        WARN = "WARN", "Advertencia (WARN)"
        FAIL = "FAIL", "Fallo (FAIL)"

    datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="quality_metrics",
        help_text="DataSource al que corresponde la métrica de calidad.",
    )
    structure = models.ForeignKey(
        "core.DataSourceStructure",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="quality_metrics",
        help_text="Estructura técnica (tabla, vista, colección) evaluada.",
    )
    field = models.ForeignKey(
        "core.DataSourceField",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="quality_metrics",
        help_text="Campo o columna específica evaluada, si aplica.",
    )
    artifact = models.ForeignKey(
        "core.Artifact",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="quality_metrics",
        help_text="Artefacto operativo (ETL, pipeline, job) que generó o reportó la métrica.",
    )
    metric_date = models.DateField(
        help_text="Fecha calendario de la medición de calidad.",
    )
    null_rate = models.FloatField(
        null=True,
        blank=True,
        help_text="Porcentaje de valores nulos observado (0.0 a 100.0).",
    )
    duplicate_count = models.BigIntegerField(
        default=0,
        help_text="Cantidad absoluta de registros duplicados detectados.",
    )
    duplicate_rate = models.FloatField(
        null=True,
        blank=True,
        help_text="Porcentaje de duplicidad observado (0.0 a 100.0).",
    )
    row_count = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="Cantidad total de filas o registros observados.",
    )
    size_bytes = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="Tamaño total en bytes reportado para la estructura o activo.",
    )
    freshness_seconds = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="Antigüedad o retraso de frescura en segundos respecto al origen.",
    )
    quality_score = models.FloatField(
        null=True,
        blank=True,
        help_text="Puntaje consolidado de calidad (0.0 a 100.0).",
    )
    status = models.CharField(
        max_length=10,
        choices=QualityStatus.choices,
        default=QualityStatus.PASS,
        help_text="Estado consolidado de calidad (PASS, WARN, FAIL).",
    )
    source_connector = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Identificador del conector o motor origen que reportó la métrica.",
    )
    details = models.JSONField(
        default=dict,
        blank=True,
        help_text="Detalles adicionales, umbrales evaluados o metadatos del conector.",
    )
    measured_at = models.DateTimeField(
        default=timezone.now,
        help_text="Marca de tiempo exacta en que se efectuó la medición.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-metric_date", "-measured_at", "datasource__name"]
        indexes = [
            models.Index(fields=["metric_date", "status"]),
            models.Index(fields=["datasource", "metric_date"]),
            models.Index(fields=["structure", "metric_date"]),
            models.Index(fields=["artifact", "metric_date"]),
        ]

    def clean(self) -> None:
        errors: dict[str, str] = {}
        for field_name in ("null_rate", "duplicate_rate", "quality_score"):
            value = getattr(self, field_name)
            if value is not None and (value < 0.0 or value > 100.0):
                errors[field_name] = "El porcentaje debe estar entre 0.0 y 100.0."
        if self.duplicate_count is not None and self.duplicate_count < 0:
            errors["duplicate_count"] = "El conteo de duplicados no puede ser negativo."
        if errors:
            raise ValidationError(errors)

    def __str__(self) -> str:
        target = self.structure.name if self.structure_id else self.datasource.name
        score_str = f"{self.quality_score:.1f}" if self.quality_score is not None else "N/A"
        return f"{target} ({self.metric_date}): {self.status} [{score_str}]"

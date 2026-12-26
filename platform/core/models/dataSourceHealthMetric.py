"""
Módulo del modelo DataSourceHealthMetric.

Capa: core.models.dataSourceHealthMetric
Propósito: Almacenar métricas históricas diarias de salud operativa, disponibilidad (uptime),
latencia y frescura (freshness) de los DataSources vinculados a RL Probe.
"""

from __future__ import annotations

from django.db import models


class DataSourceHealthMetric(models.Model):
    """
    ES:
    Registro diario consolidado de salud operativa, disponibilidad, latencia y frescura
    de un DataSource monitoreado mediante un nodo RL Probe.

    Propósito en el Dominio:
        Permite al plano de control mantener un histórico consultable de uptime,
        latencia promedio y frescura de sincronización por DataSource y fecha,
        sin depender de consultas síncronas constantes hacia los agentes remotos.

    EN:
    Consolidated daily record of operational health, availability, latency, and freshness
    for a DataSource monitored through a RL Probe node.
    """

    class FreshnessStatus(models.TextChoices):
        """Estado de frescura del DataSource según la antigüedad de su última sincronización."""

        FRESH = "FRESH", "Fresco"
        STALE = "STALE", "Desactualizado"
        UNKNOWN = "UNKNOWN", "Desconocido"

    datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="health_metrics",
        help_text="DataSource al que corresponde la métrica operativa.",
    )
    probe_node = models.ForeignKey(
        "core.RLProbeNode",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="health_metrics",
        help_text="Nodo RL Probe que reportó la métrica.",
    )
    target_id = models.CharField(
        max_length=150,
        help_text="Identificador del target consultado en el Probe.",
    )
    metric_date = models.DateField(
        help_text="Fecha calendario de la métrica consolidada.",
    )
    uptime_percentage = models.FloatField(
        default=0.0,
        help_text="Porcentaje de disponibilidad observado en la fecha (0.0 a 100.0).",
    )
    total_samples = models.IntegerField(
        default=0,
        help_text="Cantidad total de muestras recolectadas para la fecha.",
    )
    avg_latency_ms = models.FloatField(
        default=0.0,
        help_text="Latencia promedio de respuesta en milisegundos.",
    )
    is_up = models.BooleanField(
        default=False,
        help_text="Indica si el target se encontraba operativo en la última verificación.",
    )
    freshness_status = models.CharField(
        max_length=20,
        choices=FreshnessStatus.choices,
        default=FreshnessStatus.UNKNOWN,
        help_text="Estado de frescura calculado a partir de la última sincronización.",
    )
    last_checked_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Marca de tiempo de la última verificación registrada.",
    )
    samples_summary = models.JSONField(
        default=dict,
        blank=True,
        help_text="Resumen estructurado de muestras y metadatos de la jornada.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("datasource", "metric_date")]
        ordering = ["-metric_date", "datasource__name"]
        indexes = [
            models.Index(fields=["metric_date", "is_up"]),
            models.Index(fields=["freshness_status"]),
        ]

    def __str__(self) -> str:
        return f"{self.datasource.name} ({self.metric_date}): {self.uptime_percentage:.1f}%"

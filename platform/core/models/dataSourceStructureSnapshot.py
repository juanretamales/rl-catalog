"""
Módulo del modelo DataSourceStructureSnapshot.

Capa: core.models.dataSourceStructureSnapshot
Propósito: Registrar instantáneas históricas de esquema, volumetría y métricas de crecimiento
de las estructuras técnicas de un DataSource.
"""

from __future__ import annotations

from django.db import models


class DataSourceStructureSnapshot(models.Model):
    """
    ES:
    Representa una captura periódica del estado técnico, esquema y volumetría de una estructura.

    Propósito en el Dominio:
        Permite implementar la funcionalidad de "Time-Machine" del catálogo de datos.
        Almacena el estado histórico del esquema (versión semántica, hash de columnas)
        y la evolución de cantidades (filas, tamaño en bytes y cantidad de campos)
        a lo largo de sucesivas sincronizaciones de los agentes probe.

    Diferencia con otros modelos:
        - DataSourceStructure: Representa el estado VIGENTE de la tabla/vista.
        - DataSourceStructureSnapshot: Representa un PUNTO EN EL TIEMPO inmutable de esa estructura.
        - SchemaConflict: Representa una discrepancia que requiere resolución manual.

    EN:
    Represents a periodic snapshot of the technical schema, volumetry, and growth metrics of a structure.
    """

    class ChangeType(models.TextChoices):
        """
        ES:
        Clasificación semántica del cambio registrado en la instantánea.
        """
        INITIAL = "INITIAL", "Línea base inicial"
        MINOR_FEATURE = "MINOR_FEATURE", "Adición de columnas / cambios compatibles"
        MAJOR_BREAKING = "MAJOR_BREAKING", "Cambio crítico / columnas ausentes o tipos incompatibles"
        PATCH_METADATA = "PATCH_METADATA", "Cambios menores en comentarios DDL o metadatos"
        VOLUME_METRIC = "VOLUME_METRIC", "Actualización periódica de volumetría"
        DROPPED_IN_SOURCE = "DROPPED_IN_SOURCE", "Estructura eliminada en el motor origen"
        RESTORED = "RESTORED", "Estructura o columna restaurada"

    structure = models.ForeignKey(
        "core.DataSourceStructure",
        on_delete=models.CASCADE,
        related_name="snapshots",
        help_text="Estructura técnica (tabla, vista) a la que pertenece esta instantánea."
    )

    version_label = models.CharField(
        max_length=50,
        default="v1.0.0",
        help_text="Etiqueta de versión semántica (ej. v1.0.0, v1.1.0, v2.0.0)."
    )

    schema_hash = models.CharField(
        max_length=64,
        blank=True,
        default="",
        help_text="Hash SHA-256 de las columnas, tipos y constraints para detección rápida de cambios."
    )

    row_count = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="Cantidad aproximada o exacta de filas al momento de la captura."
    )

    size_bytes = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="Tamaño ocupado en disco en bytes reportado por el motor."
    )

    field_count = models.PositiveIntegerField(
        default=0,
        help_text="Cantidad de campos o columnas activas en esta versión."
    )

    delta_rows = models.BigIntegerField(
        default=0,
        help_text="Incremento o decremento de filas respecto al snapshot anterior (+Δ filas)."
    )

    delta_bytes = models.BigIntegerField(
        default=0,
        help_text="Incremento o decremento de tamaño en bytes respecto al snapshot anterior (+Δ bytes)."
    )

    delta_fields = models.IntegerField(
        default=0,
        help_text="Diferencia neta en la cantidad de campos respecto al snapshot anterior."
    )

    change_type = models.CharField(
        max_length=30,
        choices=ChangeType.choices,
        default=ChangeType.INITIAL,
        help_text="Naturaleza del cambio detectado en la sincronización."
    )

    change_summary = models.CharField(
        max_length=500,
        blank=True,
        default="",
        help_text="Resumen legible de los cambios ocurridos (ej. '+2 columnas, +15,000 filas')."
    )

    diff_details = models.JSONField(
        blank=True,
        null=True,
        help_text="Detalle estructurado JSON de las columnas añadidas, modificadas o ausentes."
    )

    probe_node = models.ForeignKey(
        "core.RLProbeNode",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="structure_snapshots",
        help_text="Nodo probe que capturó y reportó esta instantánea."
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha y hora de creación de la instantánea."
    )

    class Meta:
        ordering = ["structure", "-created_at"]
        indexes = [
            models.Index(fields=["structure", "-created_at"]),
            models.Index(fields=["version_label"]),
            models.Index(fields=["change_type"]),
        ]

    def __str__(self) -> str:
        return f"{self.structure.name} [{self.version_label}] - {self.get_change_type_display()} ({self.created_at})"

"""
Módulo del modelo SchemaConflict.

Capa: core.models.schemaConflict
Propósito: Modelar discrepancias y conflictos de esquema entre la base de datos origen
y el catálogo de datos para su resolución mediante la interfaz 3-way merge en el panel.
"""

from __future__ import annotations

from django.conf import settings
from django.db import models


class SchemaConflict(models.Model):
    """
    ES:
    Representa una discrepancia o conflicto entre lo reportado por el probe en la base de datos
    y lo registrado en el catálogo RL Catalog que requiere revisión o aprobación humana.

    Propósito en el Dominio:
        Evita que las sincronizaciones automáticas apliquen cambios destructivos a ciegas
        (como eliminar columnas con linaje activo o cambiar tipos incompatibles).
        Almacena el estado "Ours" (catálogo) y "Theirs" (base de datos) para permitir
        una resolución visual granular (aceptar BD, mantener catálogo o edición híbrida).

    Diferencia con otros modelos:
        - DataSourceField: La entidad del campo vigente.
        - DataSourceStructureSnapshot: El historial temporal de snapshots.
        - SchemaConflict: La bandeja de trabajo de discrepancias pendientes de decisión.

    EN:
    Represents a schema conflict between incoming database metadata and catalog state requiring human resolution.
    """

    class ConflictType(models.TextChoices):
        """
        ES:
        Naturaleza del conflicto detectado.
        """
        FIELD_MISSING = "FIELD_MISSING", "Columna no detectada en BD (posible DROP accidental)"
        TYPE_INCOMPATIBLE = "TYPE_INCOMPATIBLE", "Tipo de dato alterado de forma incompatible"
        NULLABILITY_RESTRICTED = "NULLABILITY_RESTRICTED", "Campo pasó de admitir NULL a requerir valor (NOT NULL)"
        TABLE_DROPPED = "TABLE_DROPPED", "Estructura completa eliminada en el motor origen"
        DDL_COMMENT_DIFF = "DDL_COMMENT_DIFF", "Discrepancia entre comentario DDL y descripción de catálogo"

    class Status(models.TextChoices):
        """
        ES:
        Estado del conflicto.
        """
        PENDING = "PENDING", "Pendiente de resolución"
        RESOLVED = "RESOLVED", "Resuelto"
        IGNORED = "IGNORED", "Descartado / Ignorado"

    class ResolutionStrategy(models.TextChoices):
        """
        ES:
        Estrategia adoptada por el usuario para resolver el conflicto.
        """
        ACCEPT_SOURCE = "ACCEPT_SOURCE", "Aceptar estado de la base de datos (Theirs)"
        KEEP_CATALOG = "KEEP_CATALOG", "Conservar estado del catálogo (Ours)"
        HYBRID_MERGE = "HYBRID_MERGE", "Combinación / Edición manual"

    structure = models.ForeignKey(
        "core.DataSourceStructure",
        on_delete=models.CASCADE,
        related_name="schema_conflicts",
        help_text="Estructura técnica (tabla, vista) afectada por el conflicto."
    )

    field_name = models.CharField(
        max_length=255,
        blank=True,
        default="",
        help_text="Nombre de la columna en conflicto (vacío si es un conflicto a nivel de tabla completa)."
    )

    conflict_type = models.CharField(
        max_length=40,
        choices=ConflictType.choices,
        help_text="Tipo de discrepancia detectada."
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        help_text="Estado de resolución del conflicto."
    )

    catalog_value = models.JSONField(
        blank=True,
        null=True,
        help_text="Estado o valor registrado en RL Catalog (Ours / Catálogo)."
    )

    source_value = models.JSONField(
        blank=True,
        null=True,
        help_text="Estado o valor detectado en el motor de base de datos por el probe (Theirs / BD)."
    )

    resolution_strategy = models.CharField(
        max_length=30,
        choices=ResolutionStrategy.choices,
        blank=True,
        default="",
        help_text="Estrategia seleccionada por el administrador para resolver la discrepancia."
    )

    resolution_notes = models.TextField(
        blank=True,
        default="",
        help_text="Justificación o notas de auditoría ingresadas al resolver el conflicto."
    )

    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="resolved_schema_conflicts",
        help_text="Usuario administrador o Data Steward que resolvió la discrepancia."
    )

    resolved_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha y hora de resolución del conflicto."
    )

    probe_node = models.ForeignKey(
        "core.RLProbeNode",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="schema_conflicts",
        help_text="Nodo probe que detectó la discrepancia."
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha y hora de detección del conflicto."
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["structure", "status"]),
            models.Index(fields=["status"]),
            models.Index(fields=["conflict_type"]),
        ]

    def __str__(self) -> str:
        target = f"{self.structure.name}.{self.field_name}" if self.field_name else self.structure.name
        return f"[{self.get_status_display()}] {target} - {self.get_conflict_type_display()}"

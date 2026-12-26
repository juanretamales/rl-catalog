"""
Servicio de reconciliación de esquemas y preservación de gobernanza.

Capa: core.services.schema.reconciliation_service
Propósito: Aplicar de forma idempotente y segura los cambios de esquema reportados por rl-probe,
asegurando cero pérdida de datos ante rollbacks o eliminaciones accidentales, y preservando
intacta la documentación humana de negocio.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from django.db import transaction
from django.utils import timezone

from core.models.dataSourceField import DataSourceField
from core.models.dataSourceStructure import DataSourceStructure
from core.models.dataSourceStructureSnapshot import DataSourceStructureSnapshot
from core.models.rlProbeNode import RLProbeNode
from core.models.schemaConflict import SchemaConflict
from core.services.schema.diff_calculator import SchemaDiffCalculator, SchemaDiffResult


class SchemaReconciliationService:
    """
    Servicio de reconciliación de esquemas para RL Catalog.
    Fusiona la realidad técnica de la BD con la gobernanza del catálogo.
    """

    @staticmethod
    def map_data_type(type_str: str) -> str:
        """Mapea tipos de datos SQL a tipos canónicos de RL Catalog."""
        t = (type_str or "").upper()
        if any(k in t for k in ("INT", "SERIAL", "NUMBER", "DECIMAL", "NUMERIC", "BIGINT")):
            return DataSourceField.DataType.INTEGER
        if any(k in t for k in ("FLOAT", "DOUBLE", "REAL")):
            return DataSourceField.DataType.FLOAT
        if any(k in t for k in ("BOOL", "BIT")):
            return DataSourceField.DataType.BOOLEAN
        if "DATETIME" in t or "TIMESTAMP" in t:
            return DataSourceField.DataType.DATETIME
        if "DATE" in t:
            return DataSourceField.DataType.DATE
        if any(k in t for k in ("JSON", "JSONB", "DOCUMENT")):
            return DataSourceField.DataType.JSON
        return DataSourceField.DataType.STRING

    @classmethod
    @transaction.atomic
    def reconcile(
        cls,
        structure: DataSourceStructure,
        incoming_fields: List[Dict[str, Any]],
        incoming_row_count: Optional[int] = None,
        incoming_size_bytes: Optional[int] = None,
        probe_node: Optional[RLProbeNode] = None,
        is_dropped_in_source: bool = False,
    ) -> Dict[str, Any]:
        """
        Reconcilia la estructura técnica con el payload del probe.
        """
        now = timezone.now()

        # 1. Caso de Estructura Eliminada en el Motor (DROP TABLE)
        if is_dropped_in_source:
            structure.is_dropped_in_source = True
            structure.dropped_at = now
            structure.status = DataSourceStructure.Status.DELETED
            structure.save(update_fields=["is_dropped_in_source", "dropped_at", "status"])

            # Crear conflicto de tabla eliminada
            SchemaConflict.objects.get_or_create(
                structure=structure,
                field_name="",
                conflict_type=SchemaConflict.ConflictType.TABLE_DROPPED,
                status=SchemaConflict.Status.PENDING,
                defaults={
                    "catalog_value": {"name": structure.name, "status": "ACTIVE"},
                    "source_value": {"is_dropped": True, "detected_at": now.isoformat()},
                    "probe_node": probe_node,
                },
            )

            # Snapshot de eliminación
            snapshot = DataSourceStructureSnapshot.objects.create(
                structure=structure,
                version_label=structure.current_version,
                change_type=DataSourceStructureSnapshot.ChangeType.DROPPED_IN_SOURCE,
                change_summary=f"Estructura eliminada en el motor origen detectada por probe '{probe_node}'",
                probe_node=probe_node,
                field_count=structure.fields.filter(status=DataSourceField.Status.ACTIVE).count(),
            )

            return {
                "structure_id": structure.id,
                "status": "DROPPED_IN_SOURCE",
                "snapshot_id": snapshot.id,
                "conflicts_created": 1,
            }

        # 2. Si la tabla estaba marcada como eliminada y volvió a aparecer, reactivarla
        if structure.is_dropped_in_source:
            structure.is_dropped_in_source = False
            structure.dropped_at = None
            structure.status = DataSourceStructure.Status.ACTIVE
            structure.save(update_fields=["is_dropped_in_source", "dropped_at", "status"])

        # 3. Calcular diferencias
        diff: SchemaDiffResult = SchemaDiffCalculator.calculate_diff(
            structure=structure,
            incoming_fields=incoming_fields,
            incoming_row_count=incoming_row_count,
            incoming_size_bytes=incoming_size_bytes,
        )

        conflicts_created = 0

        # 4. Procesar columnas añadidas
        sort_order = (structure.fields.count() * 10)
        for in_field in diff.added_fields:
            sort_order += 10
            f_name = in_field.get("name", "")
            f_type = in_field.get("type", "")
            f_desc = (in_field.get("description") or "").strip()

            meta = {"native_type": f_type}
            if in_field.get("default_value") is not None:
                meta["default_value"] = in_field.get("default_value")
            if in_field.get("referenced_table"):
                meta["referenced_table"] = in_field.get("referenced_table")
            if in_field.get("referenced_column"):
                meta["referenced_column"] = in_field.get("referenced_column")

            DataSourceField.objects.create(
                structure=structure,
                name=f_name,
                display_name=in_field.get("display_name") or f_name,
                data_type=cls.map_data_type(f_type),
                description="",  # Reservado para gobernanza humana
                source_description=f_desc,  # Comentario original del DDL
                is_nullable=in_field.get("nullable", True),
                is_primary_key=in_field.get("is_pk", False),
                is_foreign_key=in_field.get("is_fk", False),
                sort_order=sort_order,
                metadata=meta,
                status=DataSourceField.Status.ACTIVE,
                is_missing_in_source=False,
            )

        # 5. Procesar columnas restauradas (reaparecidas tras un accidente o rollback)
        for restored in diff.restored_fields:
            restored.status = DataSourceField.Status.ACTIVE
            restored.is_missing_in_source = False
            restored.missing_since = None
            restored.save(update_fields=["status", "is_missing_in_source", "missing_since"])

            # Si existía un conflicto pendiente para esta columna, resolverlo automáticamente
            SchemaConflict.objects.filter(
                structure=structure,
                field_name=restored.name,
                status=SchemaConflict.Status.PENDING,
            ).update(
                status=SchemaConflict.Status.RESOLVED,
                resolution_strategy=SchemaConflict.ResolutionStrategy.ACCEPT_SOURCE,
                resolution_notes="Columna restaurada automáticamente al detectarse nuevamente en el motor de base de datos.",
                resolved_at=now,
            )

        # 6. Procesar columnas ausentes en la BD (marcar como missing, JAMÁS borrar físicamente)
        for missing in diff.missing_fields:
            missing.status = DataSourceField.Status.MISSING_IN_SOURCE
            missing.is_missing_in_source = True
            missing.missing_since = now
            missing.save(update_fields=["status", "is_missing_in_source", "missing_since"])

            # Crear conflicto para la bandeja de resolución
            _, created = SchemaConflict.objects.get_or_create(
                structure=structure,
                field_name=missing.name,
                conflict_type=SchemaConflict.ConflictType.FIELD_MISSING,
                status=SchemaConflict.Status.PENDING,
                defaults={
                    "catalog_value": {
                        "name": missing.name,
                        "data_type": missing.data_type,
                        "description": missing.description,
                    },
                    "source_value": None,
                    "probe_node": probe_node,
                },
            )
            if created:
                conflicts_created += 1

        # 7. Procesar columnas modificadas
        for existing, changes in diff.modified_fields:
            fields_to_update = []
            for ch in changes:
                if ch.change_type == "DDL_COMMENT_CHANGED":
                    existing.source_description = ch.new_value
                    fields_to_update.append("source_description")
                elif ch.change_type == "NULLABILITY_RESTRICTED":
                    existing.is_nullable = False
                    fields_to_update.append("is_nullable")
                    # Crear conflicto por restricción de nulabilidad
                    SchemaConflict.objects.get_or_create(
                        structure=structure,
                        field_name=existing.name,
                        conflict_type=SchemaConflict.ConflictType.NULLABILITY_RESTRICTED,
                        status=SchemaConflict.Status.PENDING,
                        defaults={
                            "catalog_value": {"is_nullable": True},
                            "source_value": {"is_nullable": False},
                            "probe_node": probe_node,
                        },
                    )
                    conflicts_created += 1
                elif ch.change_type == "NULLABILITY_RELAXED":
                    existing.is_nullable = True
                    fields_to_update.append("is_nullable")
                elif ch.change_type == "TYPE_CHANGED":
                    existing.metadata = existing.metadata or {}
                    existing.metadata["native_type"] = ch.new_value
                    existing.data_type = cls.map_data_type(ch.new_value)
                    fields_to_update.extend(["metadata", "data_type"])
                    # Crear conflicto por cambio incompatible de tipo
                    SchemaConflict.objects.get_or_create(
                        structure=structure,
                        field_name=existing.name,
                        conflict_type=SchemaConflict.ConflictType.TYPE_INCOMPATIBLE,
                        status=SchemaConflict.Status.PENDING,
                        defaults={
                            "catalog_value": {"type": ch.old_value},
                            "source_value": {"type": ch.new_value},
                            "probe_node": probe_node,
                        },
                    )
                    conflicts_created += 1

            if fields_to_update:
                existing.save(update_fields=list(set(fields_to_update)))

        # 7b. Sincronizar metadata FK (referenced_table / referenced_column) en campos existentes
        incoming_by_name = {f.get("name"): f for f in incoming_fields if f.get("name")}
        if incoming_by_name:
            for field_obj in structure.fields.filter(name__in=incoming_by_name.keys()):
                in_f = incoming_by_name[field_obj.name]
                ref_table = in_f.get("referenced_table")
                ref_col = in_f.get("referenced_column")
                if not ref_table and not ref_col:
                    continue
                meta = dict(field_obj.metadata or {})
                changed = False
                if ref_table and meta.get("referenced_table") != ref_table:
                    meta["referenced_table"] = ref_table
                    changed = True
                if ref_col and meta.get("referenced_column") != ref_col:
                    meta["referenced_column"] = ref_col
                    changed = True
                if changed:
                    field_obj.metadata = meta
                    field_obj.save(update_fields=["metadata"])

        # 8. Actualizar versión en la estructura
        structure.current_version = diff.next_version
        structure.save(update_fields=["current_version"])

        # 9. Guardar Snapshot de Línea de Tiempo (Time-Machine)
        diff_payload = {
            "added": [f.get("name") for f in diff.added_fields],
            "missing": [f.name for f in diff.missing_fields],
            "restored": [f.name for f in diff.restored_fields],
            "modified": [f[0].name for f in diff.modified_fields],
        }

        active_fields_count = structure.fields.filter(status=DataSourceField.Status.ACTIVE).count()

        snapshot = DataSourceStructureSnapshot.objects.create(
            structure=structure,
            version_label=diff.next_version,
            schema_hash=diff.schema_hash,
            row_count=incoming_row_count,
            size_bytes=incoming_size_bytes,
            field_count=active_fields_count,
            delta_rows=diff.delta_rows,
            delta_bytes=diff.delta_bytes,
            delta_fields=diff.delta_fields,
            change_type=diff.change_type,
            change_summary=diff.summary,
            diff_details=diff_payload,
            probe_node=probe_node,
        )

        return {
            "structure_id": structure.id,
            "version": diff.next_version,
            "change_type": diff.change_type,
            "summary": diff.summary,
            "snapshot_id": snapshot.id,
            "conflicts_created": conflicts_created,
            "added": len(diff.added_fields),
            "missing": len(diff.missing_fields),
            "restored": len(diff.restored_fields),
            "modified": len(diff.modified_fields),
            "delta_rows": diff.delta_rows,
            "delta_bytes": diff.delta_bytes,
        }

"""
Calculador de diferencias de esquema (Schema Diff Calculator).

Capa: core.services.schema.diff_calculator
Propósito: Analizar la discrepancia entre el estado actual de una estructura en el catálogo
y el payload de introspección reportado por rl-probe, determinando la clasificación SemVer
y los deltas de volumetría.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from core.models.dataSourceField import DataSourceField
from core.models.dataSourceStructure import DataSourceStructure
from core.models.dataSourceStructureSnapshot import DataSourceStructureSnapshot


@dataclass
class FieldChange:
    """Detalle de un cambio sobre una columna existente."""
    field_name: str
    change_type: str  # 'TYPE_CHANGED', 'NULLABILITY_RESTRICTED', 'NULLABILITY_RELAXED', 'DDL_COMMENT_CHANGED'
    old_value: Any
    new_value: Any
    is_breaking: bool = False


@dataclass
class SchemaDiffResult:
    """Resultado del análisis de diferencias de esquema y volumetría."""
    structure: DataSourceStructure
    added_fields: List[Dict[str, Any]] = field(default_factory=list)
    missing_fields: List[DataSourceField] = field(default_factory=list)
    restored_fields: List[DataSourceField] = field(default_factory=list)
    modified_fields: List[Tuple[DataSourceField, List[FieldChange]]] = field(default_factory=list)
    unchanged_fields: List[DataSourceField] = field(default_factory=list)

    change_type: str = DataSourceStructureSnapshot.ChangeType.PATCH_METADATA
    next_version: str = "v1.0.0"
    schema_hash: str = ""
    delta_rows: int = 0
    delta_bytes: int = 0
    delta_fields: int = 0
    summary: str = ""
    has_conflicts: bool = False


class SchemaDiffCalculator:
    """
    Motor analítico de diferencias de esquema para RL Catalog.
    Compara las columnas actuales contra el payload del probe y computa SemVer.
    """

    @staticmethod
    def compute_schema_hash(fields_signature: List[Dict[str, Any]]) -> str:
        """Calcula un hash SHA-256 reproducible a partir de la firma de columnas."""
        sorted_sig = sorted(
            fields_signature,
            key=lambda x: x.get("name", "").lower()
        )
        payload = json.dumps(sorted_sig, sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    @staticmethod
    def increment_semver(current_version: str, impact: str) -> str:
        """
        Incrementa la versión semántica según el impacto:
        - MAJOR_BREAKING: v1.2.3 -> v2.0.0
        - MINOR_FEATURE:  v1.2.3 -> v1.3.0
        - PATCH_METADATA: v1.2.3 -> v1.2.4
        """
        match = re.match(r"^v?(\d+)\.(\d+)\.(\d+)$", current_version or "v1.0.0")
        if not match:
            major, minor, patch = 1, 0, 0
        else:
            major, minor, patch = int(match.group(1)), int(match.group(2)), int(match.group(3))

        if impact == DataSourceStructureSnapshot.ChangeType.MAJOR_BREAKING:
            major += 1
            minor = 0
            patch = 0
        elif impact == DataSourceStructureSnapshot.ChangeType.MINOR_FEATURE:
            minor += 1
            patch = 0
        elif impact in (DataSourceStructureSnapshot.ChangeType.PATCH_METADATA, DataSourceStructureSnapshot.ChangeType.VOLUME_METRIC):
            patch += 1

        return f"v{major}.{minor}.{patch}"

    @classmethod
    def calculate_diff(
        cls,
        structure: DataSourceStructure,
        incoming_fields: List[Dict[str, Any]],
        incoming_row_count: Optional[int] = None,
        incoming_size_bytes: Optional[int] = None,
    ) -> SchemaDiffResult:
        """
        Ejecuta el cálculo diferencial entre el catálogo actual y el payload entrante.
        """
        existing_fields = {f.name.lower(): f for f in structure.fields.all()}
        incoming_fields_map = {f.get("name", "").lower(): f for f in incoming_fields if f.get("name")}

        added_fields: List[Dict[str, Any]] = []
        missing_fields: List[DataSourceField] = []
        restored_fields: List[DataSourceField] = []
        modified_fields: List[Tuple[DataSourceField, List[FieldChange]]] = []
        unchanged_fields: List[DataSourceField] = []

        is_breaking = False
        is_feature = False
        has_metadata_change = False

        # 1. Identificar columnas añadidas o restauradas
        for name_lower, in_field in incoming_fields_map.items():
            if name_lower not in existing_fields:
                added_fields.append(in_field)
                is_feature = True
            else:
                existing = existing_fields[name_lower]
                if existing.is_missing_in_source or existing.status == DataSourceField.Status.MISSING_IN_SOURCE:
                    restored_fields.append(existing)
                    is_feature = True

        # 2. Identificar columnas ausentes en la BD (posibles eliminaciones)
        for name_lower, existing in existing_fields.items():
            if name_lower not in incoming_fields_map:
                if existing.status == DataSourceField.Status.ACTIVE:
                    missing_fields.append(existing)
                    is_breaking = True  # Columna ausente se considera breaking change

        # 3. Identificar modificaciones sobre columnas coincidentes
        for name_lower, in_field in incoming_fields_map.items():
            if name_lower in existing_fields:
                existing = existing_fields[name_lower]
                changes: List[FieldChange] = []

                # Comparar nulabilidad (True -> False es breaking)
                new_nullable = in_field.get("nullable", True)
                if existing.is_nullable and not new_nullable:
                    changes.append(FieldChange("is_nullable", "NULLABILITY_RESTRICTED", True, False, is_breaking=True))
                    is_breaking = True
                elif not existing.is_nullable and new_nullable:
                    changes.append(FieldChange("is_nullable", "NULLABILITY_RELAXED", False, True, is_breaking=False))
                    has_metadata_change = True

                # Comparar tipo nativo de base de datos
                old_native = (existing.metadata or {}).get("original_type") or (existing.metadata or {}).get("native_type", "")
                new_native = in_field.get("type", "")
                if new_native and old_native and new_native.lower() != old_native.lower():
                    changes.append(FieldChange("native_type", "TYPE_CHANGED", old_native, new_native, is_breaking=True))
                    is_breaking = True

                # Comparar comentarios DDL
                new_ddl_desc = (in_field.get("description") or "").strip()
                if new_ddl_desc and new_ddl_desc != existing.source_description.strip():
                    changes.append(FieldChange("source_description", "DDL_COMMENT_CHANGED", existing.source_description, new_ddl_desc))
                    has_metadata_change = True

                if changes:
                    modified_fields.append((existing, changes))
                else:
                    if existing not in restored_fields and existing not in missing_fields:
                        unchanged_fields.append(existing)

        # 4. Clasificación de Impacto SemVer
        last_snapshot = structure.snapshots.first()
        is_initial = last_snapshot is None and not existing_fields

        if is_initial:
            change_type = DataSourceStructureSnapshot.ChangeType.INITIAL
            next_version = "v1.0.0"
        elif is_breaking:
            change_type = DataSourceStructureSnapshot.ChangeType.MAJOR_BREAKING
            next_version = cls.increment_semver(structure.current_version, change_type)
        elif is_feature:
            change_type = DataSourceStructureSnapshot.ChangeType.MINOR_FEATURE
            next_version = cls.increment_semver(structure.current_version, change_type)
        elif has_metadata_change:
            change_type = DataSourceStructureSnapshot.ChangeType.PATCH_METADATA
            next_version = cls.increment_semver(structure.current_version, change_type)
        else:
            change_type = DataSourceStructureSnapshot.ChangeType.VOLUME_METRIC
            next_version = structure.current_version or "v1.0.0"

        # 5. Cálculo de Deltas de Volumetría
        prev_rows = (last_snapshot.row_count if last_snapshot else None) or 0
        prev_bytes = (last_snapshot.size_bytes if last_snapshot else None) or 0
        prev_fields = (last_snapshot.field_count if last_snapshot else None) or len(existing_fields)

        cur_rows = incoming_row_count if incoming_row_count is not None else prev_rows
        cur_bytes = incoming_size_bytes if incoming_size_bytes is not None else prev_bytes
        cur_fields = len(incoming_fields)

        delta_rows = cur_rows - prev_rows if incoming_row_count is not None and last_snapshot else 0
        delta_bytes = cur_bytes - prev_bytes if incoming_size_bytes is not None and last_snapshot else 0
        delta_fields = cur_fields - prev_fields if last_snapshot else 0

        # 6. Firma de hash de esquema
        hash_payload = [
            {
                "name": f.get("name", ""),
                "type": f.get("type", ""),
                "nullable": f.get("nullable", True),
                "is_pk": f.get("is_pk", False),
            }
            for f in incoming_fields
        ]
        schema_hash = cls.compute_schema_hash(hash_payload)

        # 7. Resumen textual amigable
        parts = []
        if added_fields:
            parts.append(f"+{len(added_fields)} col. añadidas")
        if missing_fields:
            parts.append(f"{len(missing_fields)} col. ausentes en BD")
        if restored_fields:
            parts.append(f"{len(restored_fields)} col. restauradas")
        if modified_fields:
            parts.append(f"{len(modified_fields)} col. modificadas")
        if delta_rows != 0:
            sign = "+" if delta_rows > 0 else ""
            parts.append(f"{sign}{delta_rows:,} filas")

        summary = ", ".join(parts) if parts else "Sincronización sin cambios estructurales"

        return SchemaDiffResult(
            structure=structure,
            added_fields=added_fields,
            missing_fields=missing_fields,
            restored_fields=restored_fields,
            modified_fields=modified_fields,
            unchanged_fields=unchanged_fields,
            change_type=change_type,
            next_version=next_version,
            schema_hash=schema_hash,
            delta_rows=delta_rows,
            delta_bytes=delta_bytes,
            delta_fields=delta_fields,
            summary=summary,
            has_conflicts=is_breaking,
        )

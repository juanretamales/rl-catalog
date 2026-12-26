from typing import Any, Dict, Iterable, Optional

from core.models import DataSource, DataSourceStructure

_DIAGRAMMABLE_ERD_KINDS = {
    DataSourceStructure.Kind.TABLE,
    DataSourceStructure.Kind.VIEW,
    DataSourceStructure.Kind.COLLECTION,
}


def _extract_diagram_structures(
    root_structures: Iterable[DataSourceStructure],
) -> list[DataSourceStructure]:
    """Extrae nodos diagramables (tablas, vistas, colecciones o endpoints)."""
    items: list[DataSourceStructure] = []
    seen: set[int] = set()
    for root in root_structures:
        children = list(root.children.all())
        if root.kind == DataSourceStructure.Kind.SCHEMA and children:
            for child in children:
                if child.id not in seen:
                    items.append(child)
                    seen.add(child.id)
        elif root.kind in _DIAGRAMMABLE_ERD_KINDS or root.kind == DataSourceStructure.Kind.ENDPOINT:
            if root.id not in seen:
                items.append(root)
                seen.add(root.id)
            for child in children:
                if child.id not in seen and (
                    child.kind in _DIAGRAMMABLE_ERD_KINDS
                    or child.kind == DataSourceStructure.Kind.ENDPOINT
                ):
                    items.append(child)
                    seen.add(child.id)
    return items


def build_datasource_diagram(
    datasource: DataSource,
    root_structures: Iterable[DataSourceStructure],
    structure_ds_map: Optional[Dict[int, DataSource]] = None,
) -> Optional[Dict[str, Any]]:
    """
    ES:
    Construye el payload del diagrama estructural (`mode: "erd"` o `mode: "api"`)
    para VueFlow a partir de las estructuras raíz y sus campos (incluyendo PK/FK
    y `linked_code` hacia DataSources hijos visibles). Retorna `None` si no hay
    estructuras diagramables.

    EN:
    Builds the structural diagram payload (`mode: "erd"` or `mode: "api"`) for
    VueFlow from root structures and their fields. Returns `None` if no
    diagrammable structures exist.
    """
    structs = _extract_diagram_structures(root_structures)
    if not structs:
        return None

    ds_map = structure_ds_map or {}
    has_endpoints = any(s.kind == DataSourceStructure.Kind.ENDPOINT for s in structs)
    mode = "api" if has_endpoints else "erd"

    nodes = []
    lookup_by_name: Dict[str, DataSourceStructure] = {}
    lookup_by_qualified: Dict[tuple[str, str], DataSourceStructure] = {}

    cols = 3
    x_gap = 340
    y_gap = 280

    for idx, struct in enumerate(structs):
        schema_name = struct.parent.name if struct.parent_id and struct.parent else ""
        lookup_by_name.setdefault(struct.name.lower(), struct)
        if schema_name:
            lookup_by_qualified[(schema_name.lower(), struct.name.lower())] = struct

        linked_ds = ds_map.get(struct.id)
        fields_payload = []
        for f in struct.fields.all():
            meta = f.metadata or {}
            fields_payload.append(
                {
                    "name": f.name,
                    "display_name": f.display_name or f.name,
                    "data_type": f.data_type,
                    "native_type": meta.get("native_type") or meta.get("original_type") or f.data_type,
                    "is_pk": bool(f.is_primary_key),
                    "is_fk": bool(f.is_foreign_key),
                    "is_nullable": bool(f.is_nullable),
                    "referenced_table": meta.get("referenced_table") or "",
                    "referenced_column": meta.get("referenced_column") or "",
                }
            )

        nodes.append(
            {
                "id": f"struct-{struct.id}",
                "type": "erdNode" if mode == "erd" else "apiNode",
                "position": {
                    "x": 40 + (idx % cols) * x_gap,
                    "y": 40 + (idx // cols) * y_gap,
                },
                "data": {
                    "structure_id": struct.id,
                    "name": struct.name,
                    "display_name": struct.display_name or struct.name,
                    "kind": struct.kind,
                    "kind_label": struct.get_kind_display(),
                    "schema_name": schema_name,
                    "linked_code": linked_ds.code if linked_ds else None,
                    "fields": fields_payload,
                },
            }
        )

    edges = []
    if mode == "erd":
        for struct in structs:
            schema_name = (
                struct.parent.name.lower() if struct.parent_id and struct.parent else ""
            )
            for f in struct.fields.all():
                if not f.is_foreign_key:
                    continue
                meta = f.metadata or {}
                ref_table = (meta.get("referenced_table") or "").strip()
                if not ref_table:
                    continue
                ref_col = (meta.get("referenced_column") or "").strip()

                target_struct = None
                if "." in ref_table:
                    ref_schema, ref_tbl_only = ref_table.rsplit(".", 1)
                    target_struct = lookup_by_qualified.get(
                        (ref_schema.lower(), ref_tbl_only.lower())
                    ) or lookup_by_name.get(ref_tbl_only.lower())
                else:
                    if schema_name:
                        target_struct = lookup_by_qualified.get(
                            (schema_name, ref_table.lower())
                        )
                    if target_struct is None:
                        target_struct = lookup_by_name.get(ref_table.lower())

                if target_struct is None:
                    continue

                edges.append(
                    {
                        "id": f"fk-{struct.id}-{f.id}-{target_struct.id}",
                        "source": f"struct-{struct.id}",
                        "target": f"struct-{target_struct.id}",
                        "label": f"{f.name} -> {ref_col}" if ref_col else f.name,
                        "animated": False,
                        "data": {
                            "source_field": f.name,
                            "target_field": ref_col,
                        },
                    }
                )

    return {
        "mode": mode,
        "nodes": nodes,
        "edges": edges,
    }

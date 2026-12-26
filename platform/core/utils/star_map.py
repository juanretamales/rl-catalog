from typing import Any, Dict, Optional

from django.db.models import Prefetch
from django.urls import reverse

from core.models import (
    Artifact,
    DataSource,
    DataSourceField,
    DataSourceRelation,
    DataSourceStructure,
)
from core.utils.datasource_visibility import filter_visible_datasources

AI_DATASOURCE_TYPE_CODES = {
    "ai",
    "ai_model",
    "ai_volume",
    "vector_store",
    "feature_store",
    "mcp_server",
}

AI_DATASOURCE_TYPE_ICONS = {
    "ai": "bi-robot",
    "ai_model": "bi-cpu",
    "ai_volume": "bi-folder2-open",
    "vector_store": "bi-diagram-3",
    "feature_store": "bi-sliders",
    "mcp_server": "bi-plug",
}

AI_ARTIFACT_TYPES = {
    Artifact.ArtifactType.ML_TRAINING,
    Artifact.ArtifactType.RAG_PIPELINE,
    Artifact.ArtifactType.AI_AGENT,
    Artifact.ArtifactType.INFERENCE,
}

AI_ARTIFACT_TYPE_ICONS = {
    Artifact.ArtifactType.ML_TRAINING: "bi-mortarboard",
    Artifact.ArtifactType.RAG_PIPELINE: "bi-bezier2",
    Artifact.ArtifactType.AI_AGENT: "bi-robot",
    Artifact.ArtifactType.INFERENCE: "bi-lightning-charge",
}

AI_STRUCTURE_KIND_ICONS = {
    DataSourceStructure.Kind.MODEL_VERSION: "bi-tag",
    DataSourceStructure.Kind.TOOL: "bi-wrench",
    DataSourceStructure.Kind.COLLECTION: "bi-collection",
}


def _get_probe_link(datasource: DataSource):
    """Retorna el DataSourceProbeLink prefetched si existe, evitando DoesNotExist."""
    try:
        return datasource.probe_link
    except DataSource.probe_link.RelatedObjectDoesNotExist:
        return None


def build_star_map_graph(
    user,
    datasource_code: Optional[str] = None,
) -> Dict[str, Any]:
    """
    ES:
    Construye el grafo completo del Mapa Estelar (Sondas Probe, DataSources,
    Estructuras/FKs y Artefactos) respetando la visibilidad del usuario y sin
    consultas N+1. Si `datasource_code` viene informado, enfoca el grafo en ese
    DataSource y sus vecinos directos relacionados.

    EN:
    Builds the Star Map graph payload (Probe nodes, DataSources, Structures/FKs,
    and Artifacts) respecting user visibility without N+1 queries. When
    `datasource_code` is provided, focuses on that DataSource and its direct
    related neighbors.
    """
    visible_ds_qs = (
        filter_visible_datasources(DataSource.objects.all(), user)
        .select_related("data_source_type", "data_source_type__parent", "probe_link__probe_node")
        .order_by("name")
    )
    all_visible_list = list(visible_ds_qs)
    all_visible_by_code: Dict[str, DataSource] = {
        str(ds.code): ds for ds in all_visible_list
    }
    all_visible_by_id: Dict[int, DataSource] = {
        ds.id: ds for ds in all_visible_list
    }

    if not all_visible_list:
        return {"nodes": [], "edges": []}

    relations = list(
        DataSourceRelation.objects.filter(
            from_datasource_id__in=all_visible_by_id.keys(),
            to_datasource_id__in=all_visible_by_id.keys(),
        ).select_related(
            "from_datasource",
            "to_datasource",
            "from_structure",
            "to_structure",
        )
    )

    artifacts = list(
        Artifact.objects.filter(status=Artifact.Status.CREATED)
        .prefetch_related("inputs", "outputs")
        .order_by("name")
    )

    focus_code = (datasource_code or "").strip()
    if focus_code:
        focus_ds = all_visible_by_code.get(focus_code)
        if focus_ds is None:
            return {"nodes": [], "edges": []}

        focused_ds_ids: set[int] = {focus_ds.id}
        for rel in relations:
            if rel.from_datasource_id == focus_ds.id:
                focused_ds_ids.add(rel.to_datasource_id)
            elif rel.to_datasource_id == focus_ds.id:
                focused_ds_ids.add(rel.from_datasource_id)

        for art in artifacts:
            in_ids = [ds.id for ds in art.inputs.all() if ds.id in all_visible_by_id]
            out_ids = [ds.id for ds in art.outputs.all() if ds.id in all_visible_by_id]
            if focus_ds.id in in_ids or focus_ds.id in out_ids:
                focused_ds_ids.update(in_ids)
                focused_ds_ids.update(out_ids)

        selected_ds_list = [
            ds for ds in all_visible_list if ds.id in focused_ds_ids
        ]
    else:
        selected_ds_list = all_visible_list

    selected_ds_by_id: Dict[int, DataSource] = {ds.id: ds for ds in selected_ds_list}

    # Cargar estructuras y campos activos en O(1) queries
    fields_qs = DataSourceField.objects.exclude(
        status=DataSourceField.Status.DELETED
    ).order_by("sort_order", "name")

    structures = list(
        DataSourceStructure.objects.filter(
            datasource_id__in=selected_ds_by_id.keys(),
            is_dropped_in_source=False,
        )
        .exclude(status=DataSourceStructure.Status.DELETED)
        .select_related("datasource", "parent")
        .prefetch_related(Prefetch("fields", queryset=fields_qs))
        .order_by("datasource__name", "parent_id", "sort_order", "name")
    )

    # Indices en memoria para resolver linked_code sin N+1
    by_probe_and_path: Dict[tuple[int, str], DataSource] = {}
    for ds in all_visible_list:
        link = _get_probe_link(ds)
        if link and link.probe_node_id and link.source_path:
            by_probe_and_path[(link.probe_node_id, link.source_path)] = ds

    by_depends_on: Dict[tuple[int, str], DataSource] = {}
    for rel in relations:
        if rel.relation_type == DataSourceRelation.RelationType.DEPENDS_ON:
            by_depends_on[(rel.to_datasource_id, rel.from_datasource.name.lower())] = (
                rel.from_datasource
            )

    nodes: list[Dict[str, Any]] = []
    edges: list[Dict[str, Any]] = []

    # 1. Nodos Probe (Columna 0: x=60)
    probe_nodes_seen: Dict[int, Any] = {}
    for ds in selected_ds_list:
        link = _get_probe_link(ds)
        if link and link.probe_node_id and link.probe_node_id not in probe_nodes_seen:
            probe_nodes_seen[link.probe_node_id] = link.probe_node

    sorted_probes = sorted(probe_nodes_seen.values(), key=lambda p: p.name.lower())
    for idx, probe in enumerate(sorted_probes):
        nodes.append(
            {
                "id": f"probe-{probe.id}",
                "type": "default",
                "label": probe.name,
                "position": {"x": 60, "y": 80 + idx * 140},
                "data": {
                    "node_kind": "probe",
                    "label": probe.name,
                    "code": probe.code,
                    "status": probe.status,
                    "status_label": probe.get_status_display(),
                    "base_url": probe.base_url,
                    "probe_id": probe.probe_id,
                },
            }
        )

    # 2. Nodos DataSource (Columna 1: x=380) y aristas probe_link
    for idx, ds in enumerate(selected_ds_list):
        ds_node_id = f"ds-{ds.code}"
        ds_type_name = ds.data_source_type.name if ds.data_source_type else "DataSource"
        ds_type_code = ds.data_source_type.code if ds.data_source_type else ""
        is_ai_ds = bool(
            ds_type_code in AI_DATASOURCE_TYPE_CODES
            or (
                ds.data_source_type
                and ds.data_source_type.parent_id
                and ds.data_source_type.parent.code == "ai"
            )
        )
        ds_icon = (
            (ds.data_source_type.icon if ds.data_source_type and ds.data_source_type.icon else None)
            or AI_DATASOURCE_TYPE_ICONS.get(ds_type_code)
            or "bi-database"
        )
        ds_detail_url = reverse("datasource_detail", kwargs={"code": ds.code})

        nodes.append(
            {
                "id": ds_node_id,
                "type": "default",
                "label": ds.name,
                "position": {"x": 380, "y": 80 + idx * 160},
                "data": {
                    "node_kind": "datasource",
                    "label": ds.name,
                    "code": str(ds.code),
                    "type": ds_type_name,
                    "type_code": ds_type_code,
                    "layer": "ai" if is_ai_ds else "data",
                    "icon": ds_icon,
                    "is_ai": is_ai_ds,
                    "detail_url": ds_detail_url,
                    "description": ds.description or "",
                    "is_focused": bool(focus_code and str(ds.code) == focus_code),
                },
            }
        )

        link = _get_probe_link(ds)
        if link and link.probe_node_id:
            edges.append(
                {
                    "id": f"edge-probe-{link.probe_node_id}-{ds.id}",
                    "source": f"probe-{link.probe_node_id}",
                    "target": ds_node_id,
                    "label": link.probe_target,
                    "animated": False,
                    "data": {
                        "edge_kind": "probe_link",
                        "probe_target": link.probe_target,
                        "sync_status": link.sync_status,
                    },
                }
            )

    # 3. Nodos DataSourceStructure (Columna 2: raiz x=720, hijas x=1040)
    struct_ids: set[int] = {s.id for s in structures}
    has_child_structures = any(
        s.parent_id is not None and s.parent_id in struct_ids for s in structures
    )
    root_idx = 0
    child_idx = 0

    lookup_by_name: Dict[tuple[int, str], DataSourceStructure] = {}
    lookup_by_qualified: Dict[tuple[int, str, str], DataSourceStructure] = {}

    for struct in structures:
        ds = selected_ds_by_id.get(struct.datasource_id, struct.datasource)
        schema_name = struct.parent.name if struct.parent_id and struct.parent else ""
        lookup_by_name.setdefault((ds.id, struct.name.lower()), struct)
        if schema_name:
            lookup_by_qualified[(ds.id, schema_name.lower(), struct.name.lower())] = (
                struct
            )

        fields_list = list(struct.fields.all())
        fields_count = len(fields_list)
        pk_count = sum(1 for f in fields_list if f.is_primary_key)
        fk_count = sum(1 for f in fields_list if f.is_foreign_key)

        linked_ds = None
        parent_link = _get_probe_link(ds)
        if parent_link and parent_link.probe_node_id and parent_link.source_path:
            if schema_name:
                expected_path = (
                    f"{parent_link.source_path}.{schema_name}.{struct.name}"
                )
            else:
                expected_path = f"{parent_link.source_path}.{struct.name}"
            linked_ds = by_probe_and_path.get(
                (parent_link.probe_node_id, expected_path)
            )
        if linked_ds is None:
            linked_ds = by_depends_on.get((ds.id, struct.name.lower()))
        if linked_ds is not None and linked_ds.id == ds.id:
            linked_ds = None

        linked_code = str(linked_ds.code) if linked_ds else None
        linked_url = (
            reverse("datasource_detail", kwargs={"code": linked_ds.code})
            if linked_ds
            else None
        )

        is_child = struct.parent_id is not None and struct.parent_id in struct_ids
        if is_child:
            pos_x = 1040
            pos_y = 80 + child_idx * 110
            child_idx += 1
        else:
            pos_x = 720
            pos_y = 80 + root_idx * 110
            root_idx += 1

        struct_node_id = f"struct-{struct.id}"
        display_label = struct.display_name or struct.name

        nodes.append(
            {
                "id": struct_node_id,
                "type": "default",
                "label": display_label,
                "position": {"x": pos_x, "y": pos_y},
                "data": {
                    "node_kind": "structure",
                    "label": display_label,
                    "name": struct.name,
                    "kind": struct.kind,
                    "kind_label": struct.get_kind_display(),
                    "layer": (
                        "ai"
                        if struct.kind in (DataSourceStructure.Kind.MODEL_VERSION, DataSourceStructure.Kind.TOOL)
                        else "structure"
                    ),
                    "icon": AI_STRUCTURE_KIND_ICONS.get(struct.kind, "bi-table"),
                    "datasource_code": str(ds.code),
                    "datasource_name": ds.name,
                    "fields_count": fields_count,
                    "pk_count": pk_count,
                    "fk_count": fk_count,
                    "description": struct.description or "",
                    "source_description": struct.source_description or "",
                    "linked_code": linked_code,
                    "detail_url": linked_url,
                },
            }
        )

        # Arista hierarchy
        if is_child:
            edges.append(
                {
                    "id": f"edge-hier-struct-{struct.parent_id}-{struct.id}",
                    "source": f"struct-{struct.parent_id}",
                    "target": struct_node_id,
                    "animated": False,
                    "data": {"edge_kind": "hierarchy"},
                }
            )
        else:
            edges.append(
                {
                    "id": f"edge-hier-ds-{ds.id}-{struct.id}",
                    "source": f"ds-{ds.code}",
                    "target": struct_node_id,
                    "animated": False,
                    "data": {"edge_kind": "hierarchy"},
                }
            )

    # Aristas FK dentro del mismo DataSource
    for struct in structures:
        ds_id = struct.datasource_id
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
                    (ds_id, ref_schema.lower(), ref_tbl_only.lower())
                ) or lookup_by_name.get((ds_id, ref_tbl_only.lower()))
            else:
                if schema_name:
                    target_struct = lookup_by_qualified.get(
                        (ds_id, schema_name, ref_table.lower())
                    )
                if target_struct is None:
                    target_struct = lookup_by_name.get((ds_id, ref_table.lower()))

            if target_struct is None:
                continue

            fk_label = f"FK: {f.name} -> {ref_col}" if ref_col else f"FK: {f.name}"
            edges.append(
                {
                    "id": f"edge-fk-{struct.id}-{f.id}-{target_struct.id}",
                    "source": f"struct-{struct.id}",
                    "target": f"struct-{target_struct.id}",
                    "label": fk_label,
                    "animated": False,
                    "data": {
                        "edge_kind": "fk",
                        "source_field": f.name,
                        "target_field": ref_col,
                    },
                }
            )

    # 4. Aristas DataSourceRelation
    for rel in relations:
        if (
            rel.from_datasource_id not in selected_ds_by_id
            or rel.to_datasource_id not in selected_ds_by_id
        ):
            continue

        source_id = (
            f"struct-{rel.from_structure_id}"
            if rel.from_structure_id and rel.from_structure_id in struct_ids
            else f"ds-{rel.from_datasource.code}"
        )
        target_id = (
            f"struct-{rel.to_structure_id}"
            if rel.to_structure_id and rel.to_structure_id in struct_ids
            else f"ds-{rel.to_datasource.code}"
        )
        rel_label = rel.label or rel.get_relation_type_display() or "Relación"

        edges.append(
            {
                "id": f"edge-rel-{rel.id}",
                "source": source_id,
                "target": target_id,
                "label": rel_label,
                "animated": True,
                "data": {
                    "edge_kind": "relation",
                    "relation_type": rel.relation_type or "",
                    "lineage_type": rel.lineage_type or "",
                },
            }
        )

    # 5. Nodos Artifact (Columna 3) y aristas artifact_in / artifact_out
    if has_child_structures:
        art_x = 1380
    elif structures:
        art_x = 1060
    else:
        art_x = 720

    art_idx = 0
    for art in artifacts:
        visible_inputs = [
            ds for ds in art.inputs.all() if ds.id in selected_ds_by_id
        ]
        visible_outputs = [
            ds for ds in art.outputs.all() if ds.id in selected_ds_by_id
        ]
        if not visible_inputs and not visible_outputs:
            continue

        art_node_id = f"art-{art.id}"
        is_ai_art = art.artifact_type in AI_ARTIFACT_TYPES
        art_icon = AI_ARTIFACT_TYPE_ICONS.get(art.artifact_type, "bi-gear")
        nodes.append(
            {
                "id": art_node_id,
                "type": "default",
                "label": art.name,
                "position": {"x": art_x, "y": 80 + art_idx * 150},
                "data": {
                    "node_kind": "artifact",
                    "label": art.name,
                    "artifact_type": art.get_artifact_type_display(),
                    "artifact_type_code": art.artifact_type,
                    "layer": "ai" if is_ai_art else "pipeline",
                    "icon": art_icon,
                    "is_ai": is_ai_art,
                    "engine": art.engine or "",
                    "schedule": art.schedule or "",
                    "description": art.description or "",
                    "detail_url": reverse("artifact_detail", kwargs={"pk": art.id}),
                },
            }
        )
        art_idx += 1

        for ds_in in visible_inputs:
            edges.append(
                {
                    "id": f"edge-art-in-{art.id}-{ds_in.id}",
                    "source": f"ds-{ds_in.code}",
                    "target": art_node_id,
                    "label": "Input",
                    "animated": True,
                    "data": {"edge_kind": "artifact_in"},
                }
            )

        for ds_out in visible_outputs:
            edges.append(
                {
                    "id": f"edge-art-out-{art.id}-{ds_out.id}",
                    "source": art_node_id,
                    "target": f"ds-{ds_out.code}",
                    "label": "Output",
                    "animated": True,
                    "data": {"edge_kind": "artifact_out"},
                }
            )

    return {
        "nodes": nodes,
        "edges": edges,
    }

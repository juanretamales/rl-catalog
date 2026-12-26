from typing import Dict, Iterable

from core.models import DataSource, DataSourceProbeLink, DataSourceRelation, DataSourceStructure
from core.utils.datasource_visibility import can_view_datasource


def _collect_all_structures(structures: Iterable[DataSourceStructure]) -> list[DataSourceStructure]:
    """Recolecta estructuras raíz y sus hijas ya prefetched en memoria."""
    collected: list[DataSourceStructure] = []
    seen_ids: set[int] = set()
    for struct in structures:
        if struct.id not in seen_ids:
            collected.append(struct)
            seen_ids.add(struct.id)
        for child in struct.children.all():
            if child.id not in seen_ids:
                collected.append(child)
                seen_ids.add(child.id)
    return collected


def resolve_structure_datasources(
    datasource: DataSource,
    structures: Iterable[DataSourceStructure],
    user,
) -> Dict[int, DataSource]:
    """
    ES:
    Resuelve en O(1) consultas el mapeo `structure.id -> DataSource` hijo
    visible para `user`, priorizando `DataSourceProbeLink` por prefijo de
    `source_path` y usando `DataSourceRelation` como fallback.

    EN:
    Resolves `structure.id -> child DataSource` visible to `user` in O(1)
    queries using `DataSourceProbeLink` prefix matching with a
    `DataSourceRelation` fallback.
    """
    all_structs = _collect_all_structures(structures)
    if not all_structs:
        return {}

    parent_link = (
        DataSourceProbeLink.objects.filter(datasource=datasource)
        .select_related("probe_node")
        .first()
    )

    by_source_path: Dict[str, DataSource] = {}
    by_suffix: Dict[str, DataSource] = {}

    if parent_link and parent_link.probe_node_id and parent_link.source_path:
        prefix = f"{parent_link.source_path}."
        child_links = DataSourceProbeLink.objects.filter(
            probe_node_id=parent_link.probe_node_id,
            source_path__startswith=prefix,
        ).select_related(
            "datasource",
            "datasource__data_source_type",
            "datasource__visibility_level",
            "datasource__created_by",
        )
        for link in child_links:
            by_source_path[link.source_path] = link.datasource
            rel_path = link.source_path[len(prefix):]
            by_suffix[rel_path] = link.datasource
            last_part = rel_path.rsplit(".", 1)[-1]
            by_suffix.setdefault(last_part, link.datasource)

    # Fallback por relaciones jerárquicas directas (child DEPENDS_ON parent)
    by_rel_name: Dict[str, DataSource] = {}
    incoming_rels = DataSourceRelation.objects.filter(
        to_datasource=datasource,
        relation_type=DataSourceRelation.RelationType.DEPENDS_ON,
    ).select_related(
        "from_datasource",
        "from_datasource__data_source_type",
        "from_datasource__visibility_level",
        "from_datasource__created_by",
    )
    for rel in incoming_rels:
        child_ds = rel.from_datasource
        if child_ds and child_ds.id != datasource.id:
            by_rel_name[child_ds.name] = child_ds

    visibility_cache: Dict[int, bool] = {}

    def _is_visible(candidate: DataSource) -> bool:
        if candidate.id == datasource.id:
            return False
        if candidate.id not in visibility_cache:
            visibility_cache[candidate.id] = can_view_datasource(user, candidate)
        return visibility_cache[candidate.id]

    result: Dict[int, DataSource] = {}
    for struct in all_structs:
        candidate = None
        if parent_link and parent_link.source_path:
            if struct.parent_id and struct.parent:
                expected_path = f"{parent_link.source_path}.{struct.parent.name}.{struct.name}"
                candidate = by_source_path.get(expected_path)
            if candidate is None:
                expected_direct = f"{parent_link.source_path}.{struct.name}"
                candidate = by_source_path.get(expected_direct)
            if candidate is None and struct.path:
                candidate = by_source_path.get(struct.path) or by_suffix.get(struct.path)
            if candidate is None:
                candidate = by_suffix.get(struct.name)

        if candidate is None:
            candidate = by_rel_name.get(struct.name)
            if candidate is None and struct.parent_id and struct.parent:
                candidate = by_rel_name.get(f"{struct.parent.name}.{struct.name}")

        if candidate is not None and _is_visible(candidate):
            result[struct.id] = candidate

    return result

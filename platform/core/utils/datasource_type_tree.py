from collections import defaultdict

from django.db.models import Count

from core.models import DataSourceType
from core.models import DataSource


def build_datasource_type_tree(only_with_datasources=True, datasources=None):
    """
    Construye un árbol jerárquico de DataSourceType con conteo acumulado
    de DataSources por tipo y descendientes.

    - direct_count: datasources asignados directamente al tipo.
    - total_count: datasources acumulados considerando descendientes.
    - only_with_datasources=True elimina nodos con total_count = 0.
    - Omite tipos sin nombre visible.
    """
    types = list(
        DataSourceType.objects
        .filter(is_active=True)
        .exclude(name__isnull=True)
        .exclude(name__exact="")
        .order_by("sort_order", "name")
    )
    if datasources is None:
        direct_counts = dict(
            DataSource.objects
            .filter(data_source_type_id__isnull=False)
            .values("data_source_type_id")
            .annotate(total=Count("id"))
            .values_list("data_source_type_id", "total")
        )
    else:
        direct_counts = dict(
            datasources
            .filter(data_source_type_id__isnull=False)
            .values("data_source_type_id")
            .annotate(total=Count("id"))
            .values_list("data_source_type_id", "total")
        )

    nodes = {}

    for type_obj in types:
        nodes[type_obj.id] = {
            "id": type_obj.id,
            "code": type_obj.code,
            "name": type_obj.name,
            "icon": type_obj.icon,
            "parent_id": type_obj.parent_id,
            "direct_count": direct_counts.get(type_obj.id, 0),
            "total_count": 0,
            "children": [],
        }

    roots = []

    for node in nodes.values():
        parent_id = node["parent_id"]

        if parent_id and parent_id in nodes:
            nodes[parent_id]["children"].append(node)
        else:
            roots.append(node)

    def accumulate_and_prune(node):
        total = node["direct_count"]

        kept_children = []
        for child in node["children"]:
            child_total = accumulate_and_prune(child)

            if not only_with_datasources or child_total > 0:
                kept_children.append(child)
                total += child_total
            else:
                total += child_total

        node["children"] = kept_children
        node["total_count"] = total

        return total

    pruned_roots = []

    for root in roots:
        root_total = accumulate_and_prune(root)

        if not only_with_datasources or root_total > 0:
            pruned_roots.append(root)

    return {
        "nodes": pruned_roots,
        "total_types": len(pruned_roots),
        "total_datasources": sum(root["total_count"] for root in pruned_roots),
    }
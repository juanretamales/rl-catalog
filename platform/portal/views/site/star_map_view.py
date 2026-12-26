import json

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from core.models import DataSource
from core.utils.datasource_visibility import filter_visible_datasources
from core.utils.star_map import build_star_map_graph


@login_required
def star_map_view(request):
    """
    ES: Renderiza la vista interactiva del Mapa Estelar del catálogo (Site),
    permitiendo filtrar por DataSource y explorar sondas Probe, activos,
    estructuras/FKs y artefactos.
    EN: Renders the interactive Star Map view of the catalog (Site), allowing
    DataSource filtering and exploration of Probe nodes, assets, structures/FKs,
    and artifacts.
    """
    selected_datasource_code = (request.GET.get("datasource") or "").strip()
    datasources = list(
        filter_visible_datasources(DataSource.objects.all(), request.user)
        .select_related("data_source_type")
        .order_by("name")
    )
    graph_data = build_star_map_graph(
        request.user,
        datasource_code=selected_datasource_code or None,
    )

    context = {
        "star_map_json": json.dumps(graph_data),
        "datasources": datasources,
        "selected_datasource_code": selected_datasource_code,
    }
    return render(request, "portal/site/catalog/star_map.html", context)

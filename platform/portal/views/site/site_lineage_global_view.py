import json
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from core.utils.lineage import get_global_lineage_graph

@login_required
def site_lineage_global_view(request):
    """
    ES: Renderiza la vista global interactiva de linaje del catálogo (Site).
    EN: Renders the global interactive lineage view of the catalog (Site).
    """
    graph_data = get_global_lineage_graph(request.user)
    context = {
        "lineage_data_json": json.dumps(graph_data)
    }
    return render(request, "portal/site/catalog/lineage_global.html", context)

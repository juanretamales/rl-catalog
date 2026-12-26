from django.shortcuts import render, redirect
from django.db.models import Q
from django.core.paginator import Paginator
from core.models import Artifact
from core.utils.panel_permissions import can_access_panel

def panel_artifact_list_view(request):
    if not can_access_panel(request.user):
        return redirect('inicio')

    page_number = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))
    search = request.GET.get("search", "").strip()

    qs = Artifact.objects.select_related("owner").order_by("-created_at")

    if search:
        qs = qs.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search) |
            Q(engine__icontains=search)
        )

    paginator = Paginator(qs, page_size)
    page_obj = paginator.get_page(page_number)

    context = {
        "artifacts": page_obj,
        "search": search,
        "filter_search": True,
        "filter_page_size": True,
    }
    return render(request, 'panel/catalog/artifact_list.html', context)

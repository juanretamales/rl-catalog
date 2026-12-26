from django.shortcuts import render
from django.db.models import Q
from django.core.paginator import Paginator
from core.models import Artifact

def artifacts_view(request):
    search = request.GET.get("search", "").strip()
    page_size = int(request.GET.get("page_size", "10"))
    page_number = int(request.GET.get("page", "1"))

    artifacts_qs = Artifact.objects.select_related("owner").order_by("-created_at")

    if search:
        artifacts_qs = artifacts_qs.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    paginator = Paginator(artifacts_qs, page_size)
    page_obj = paginator.get_page(page_number)

    filters = {
        "search": search,
        "page_size": str(page_size),
    }

    pagination_params = request.GET.copy()
    pagination_params.pop("page", None)

    context = {
        "artifacts": page_obj,
        "filters": filters,
        "filter_search": True,
        "filter_page_size": True,
        "clear_filters_url": request.path,
        "pagination_query": pagination_params.urlencode(),
    }

    return render(request, "portal/site/catalog/artifact_list.html", context)

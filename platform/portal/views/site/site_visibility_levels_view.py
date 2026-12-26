from django.core.paginator import Paginator
from django.shortcuts import render

from core.models import VisibilityLevel

def site_visibility_levels_view(request):
    qs = VisibilityLevel.objects.all().order_by("name")

    page_number = request.GET.get("page", 1)
    page_size = int(request.GET.get("page_size", 50))
    paginator = Paginator(qs, page_size)

    query_params = request.GET.copy()
    query_params.pop("page", None)

    context = {
        "visibility_levels": paginator.get_page(page_number),
        "pagination_query": query_params.urlencode(),
    }
    return render(request, "portal/site/metadata/visibility_levels.html", context)

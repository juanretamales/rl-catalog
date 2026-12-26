from django.core.paginator import Paginator
from django.shortcuts import render

from core.models import DataDomain


def datadomains_view(request):
    qs = DataDomain.objects.exclude(status='DELETED').order_by("sort_order", "name")

    if not request.user.is_authenticated or not request.user.is_staff:
        qs = qs.filter(is_public=True, status=DataDomain.Status.ACTIVE)

    page_number = request.GET.get("page", 1)
    page_size = int(request.GET.get("page_size", 10))
    paginator = Paginator(qs, page_size)

    query_params = request.GET.copy()
    query_params.pop("page", None)

    context = {
        "data_domains": paginator.get_page(page_number),
        "pagination_query": query_params.urlencode(),
    }
    return render(request, "portal/site/knowledge/datadomains.html", context)

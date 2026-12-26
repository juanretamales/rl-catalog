from django.core.paginator import Paginator
from django.shortcuts import render

from core.models import Organization


def organizations_view(request):
    qs = Organization.objects.select_related("parent").exclude(status='DELETED').order_by("sort_order", "name")

    if not request.user.is_authenticated or not request.user.is_staff:
        qs = qs.filter(is_public=True, status=Organization.Status.ACTIVE)

    organizations_by_parent = {}
    for org in qs:
        organizations_by_parent.setdefault(org.parent_id, []).append(org)

    ordered_organizations = []

    def add_children(parent_id=None, depth=0, max_depth=10):
        if depth > max_depth:
            return

        for org in organizations_by_parent.get(parent_id, []):
            org.tree_depth = depth
            ordered_organizations.append(org)
            add_children(org.id, depth + 1, max_depth=max_depth)

    add_children()

    page_number = request.GET.get("page", 1)
    page_size = int(request.GET.get("page_size", 10))
    paginator = Paginator(ordered_organizations, page_size)

    query_params = request.GET.copy()
    query_params.pop("page", None)

    context = {
        "organizations": paginator.get_page(page_number),
        "pagination_query": query_params.urlencode(),
    }
    return render(request, "portal/site/organization/organizations.html", context)

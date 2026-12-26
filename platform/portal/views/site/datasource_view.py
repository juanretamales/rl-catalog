from django.contrib.auth.hashers import make_password
from django.shortcuts import render, redirect
from django.db.models import Q
from django.core.paginator import Paginator
from django.urls import reverse
from urllib.parse import urlencode
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.shortcuts import render, redirect
from django.db.models import Q
from django.core.paginator import Paginator
from django.urls import reverse

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from core.models import DataSource, DataSourceAttachment, DataSourceOrganization, DataSourceDomain, VisibilityLevel, DataSourceType
from core.models import DataDomain, Organization, User
# from core.utils import render_markdown_safe, render_markdown_bootstrap
from core.utils.content_utils import render_markdown_safe, render_markdown_bootstrap
from core.utils.datasource_type_tree import build_datasource_type_tree
from core.utils.datasource_visibility import filter_visible_datasources

def datasource_view(request):
    query_params_type = request.GET.copy()
    query_params_type.pop("type", None)

    query_params_filter =  {}

    page_number = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))

    search = request.GET.get("search", "").strip()
    organization_code = request.GET.get("organization", "").strip()
    domain_code = request.GET.get("domain", "").strip()
    format_value = request.GET.get("format", "").strip()
    status_value = request.GET.get("status", "").strip()
    visibility_level_code = request.GET.get("visibility_level", "").strip()
    datasource_type = request.GET.get("type")

    datasources_qs = (
        DataSource.objects
        .select_related(
            "data_source_type",
            "licence",
            "visibility_level",
            "created_by",
        )
        .prefetch_related(
            "tags",
            "domain_links__domain",
            "organization_links__organization",
        )
        .order_by("-created_at")
    )

    # Ojo: staff también es authenticated, así que este orden importa
    if request.user.is_authenticated and request.user.is_staff:
        datasources_qs = datasources_qs.filter(~Q(status=DataSource.Status.DELETED))
    elif request.user.is_authenticated:
        datasources_qs = datasources_qs.filter(
            Q(status=DataSource.Status.PUBLISHED) |
            Q(status=DataSource.Status.DRAFT, created_by=request.user)
        )
    else:
        datasources_qs = datasources_qs.filter(status=DataSource.Status.PUBLISHED)
        
    datasources_qs = filter_visible_datasources(datasources_qs, request.user)

    if search:
        datasources_qs = datasources_qs.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    if organization_code:
        datasources_qs = datasources_qs.filter(
            organization_links__organization__code=organization_code
        )

    if domain_code:
        datasources_qs = datasources_qs.filter(
            domain_links__domain__code=domain_code
        )

    if format_value:
        datasources_qs = datasources_qs.filter(
            metadata__format__iexact=format_value
        )

    if status_value:
        datasources_qs = datasources_qs.filter(status=status_value)

    if visibility_level_code:
        datasources_qs = datasources_qs.filter(
            visibility_level__code=visibility_level_code
        )

    # # sidebar type
    # datasources = DataSource.objects.select_related(
    #     "data_source_type",
    #     "organization",
    #     "domain",
    # )

    if datasource_type:
        datasources_qs = datasources_qs.filter(
            data_source_type__code=datasource_type
        )
        # actualizamos url
        query_params_filter["type"] = datasource_type

    datasources_qs = datasources_qs.distinct()

    paginator = Paginator(datasources_qs, page_size)
    page_ds = paginator.get_page(page_number)

    organizations = Organization.objects.only("code", "name").all()
    data_domains = DataDomain.objects.only("code", "name", "icon").all()

    if request.user.is_authenticated and request.user.is_staff:
        datasource_status = [
            DataSource.Status.PUBLISHED,
            DataSource.Status.DRAFT,
            DataSource.Status.DISABLED,
            DataSource.Status.DEPRECATED,
        ]
    elif request.user.is_authenticated:
        datasource_status = [
            DataSource.Status.PUBLISHED,
            DataSource.Status.DRAFT,
        ]
    else:
        datasource_status = [DataSource.Status.PUBLISHED]

    

    filters = {
    "search": request.GET.get("search", ""),
        "organization": request.GET.get("organization"),
        "domain": request.GET.get("domain"),
        "status": request.GET.get("status"),
        "visibility_level": request.GET.get("visibility_level"),
        "page_size": request.GET.get("page_size", "10"),
    }
    tree_data = build_datasource_type_tree(datasources=datasources_qs)

    query_params = request.GET.copy()
    query_params.pop("type", None)
    context_query = query_params.urlencode()

    pagination_params = request.GET.copy()
    pagination_params.pop("page", None)

    context = {
        "datasources": page_ds,
        "organizations": organizations,
        "data_domains": data_domains,
        "datasource_status": datasource_status,
        "visibility_levels": VisibilityLevel.objects.only("code", "name").all(),
        "filters":filters,
        "filter_search": True,
        "filter_organization": True,
        "filter_domain": True,
        "filter_format": True,
        "filter_status": True,
        "filter_visibility_level": True,
        "filter_page_size": True,
        "datasource_type_tree": tree_data["nodes"],
        "total_types": tree_data["total_types"],
        "total_datasources": tree_data["total_datasources"],
        "selected_type": datasource_type,
        "clear_type_url": f"{request.path}?{query_params_type.urlencode()}" if query_params_type else request.path,
        "clear_filters_url": f"{request.path}?{urlencode(query_params_filter)}" if query_params_filter else request.path,
        "context_query": context_query,
        "pagination_query": pagination_params.urlencode(),
    }

    return render(request, "portal/site/catalog/datasources.html", context)

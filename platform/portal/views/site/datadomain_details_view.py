from django.shortcuts import render, redirect
from django.db.models import Q
from django.core.paginator import Paginator
from django.urls import reverse

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from core.models import DataSource, DataSourceAttachment, DataSourceOrganization, DataSourceDomain, VisibilityLevel, DataSourceType
from core.models import DataDomain, Organization, User
from core.utils import render_markdown_safe, render_markdown_bootstrap
from core.utils import get_datasources_queryset, get_allowed_datasource_statuses

def datadomain_details_view(request, code):
    """
    Muestra el detalle de un DataDomain junto con el listado paginado
    de DataSource asociados a ese dominio.

    Reglas:
    - Si el dominio no es público, solo staff puede acceder.
    - Los DataSource visibles dependen del usuario:
        * staff: todo excepto DELETED
        * autenticado normal: PUBLISHED + sus propios DRAFT
        * anónimo: solo PUBLISHED
    """
    datadomain = get_object_or_404(DataDomain, code=code)

    # Si el dominio está eliminado, nadie puede acceder.
    if datadomain.status == 'DELETED':
        return render(request, "portal/acceso_denegado.html")

    # Si el dominio no es público, solo staff puede acceder.
    if not datadomain.is_public and not request.user.is_staff:
        return render(request, "portal/acceso_denegado.html")

    # Parámetros de paginación.
    # Se protegen con valores por defecto en caso de venir vacíos.
    try:
        page_number = int(request.GET.get("page", 1))
    except (TypeError, ValueError):
        page_number = 1

    try:
        page_size = int(request.GET.get("page_size", 10))
    except (TypeError, ValueError):
        page_size = 10

    # Parámetros de filtros.
    search = request.GET.get("search", "").strip()
    organization_code = request.GET.get("organization", "").strip()
    format_value = request.GET.get("format", "").strip()
    status_value = request.GET.get("status", "").strip()
    visibility_level_code = request.GET.get("visibility_level", "").strip()

    # Queryset principal:
    # - aplica optimización
    # - aplica visibilidad por usuario
    # - aplica filtros funcionales
    # - restringe al dominio actual usando su code
    datasources_qs = get_datasources_queryset(
        request.user,
        search=search or None,
        organization_code=organization_code or None,
        domain_code=code,
        format_value=format_value or None,
        status_value=status_value or None,
        visibility_level_code=visibility_level_code or None,
    )

    # Paginación del queryset ya filtrado.
    paginator = Paginator(datasources_qs, page_size)
    page_ds = paginator.get_page(page_number)

    # Datos auxiliares para los filtros del template.
    organizations = Organization.objects.only("code", "name").all()
    visibility_levels = VisibilityLevel.objects.only("code", "name").all()
    datasource_status = get_allowed_datasource_statuses(request.user)

    pagination_params = request.GET.copy()
    pagination_params.pop("page", None)

    context = {
        "datadomain": datadomain,
        "parent_domain": datadomain.parent,
        "child_domains": datadomain.children.all(),
        "datasources": page_ds,

        # Datos para filtros / selects
        "organizations": organizations,
        "datasource_status": datasource_status,
        "visibility_levels": visibility_levels,

        # Estado actual de filtros (útil para rehidratar el formulario)
        "current_search": search,
        "current_organization": organization_code,
        "current_format": format_value,
        "current_status": status_value,
        "current_visibility_level": visibility_level_code,
        "current_page_size": page_size,

        # Flags para activar controles en el template
        "filter_search": True,
        "filter_organization": True,
        "filter_format": True,
        "filter_status": True,
        "filter_visibility_level": True,
        "filter_page_size": True,

        # URL base del formulario/filtros
        "destino": reverse("datadomain_details", kwargs={"code": code}),
        "pagination_query": pagination_params.urlencode(),
    }

    return render(request, "portal/site/knowledge/datadomain.html", context)

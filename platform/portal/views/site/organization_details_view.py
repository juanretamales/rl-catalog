from django.contrib.auth.hashers import make_password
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

def organization_details_view(request, code):
    organization = Organization.objects.get(code=code)

    if organization.status == 'DELETED':
        return render(request, "portal/acceso_denegado.html")

    # Si la organización no es pública y el usuario no es admin, mostrar acceso denegado
    if not organization.is_public and (not request.user.is_authenticated or not request.user.is_staff):
        return render(request, "portal/acceso_denegado.html")

    # Obtiene el número de página desde la URL, por ejemplo ?page=2
    # Si no viene informado, usa 1 por defecto.
    page_number = int(request.GET.get('page', 1))

    # Obtiene el tamaño de página desde la URL, por ejemplo ?page_size=10
    # Si no viene informado, usa 10 por defecto.
    page_size = int(request.GET.get('page_size', 10))


    search = request.GET.get("search", "").strip()
    # organization_code = request.GET.get("organization", "").strip()
    domain_code = request.GET.get("domain", "").strip()
    format_value = request.GET.get("format", "").strip()
    status_value = request.GET.get("status", "").strip()
    visibility_level_code = request.GET.get("visibility_level", "").strip()

    datasources_qs = (
        DataSource.objects
        .select_related(
            'data_source_type',
            'licence',
            'visibility_level',
            'created_by'
        )
        .prefetch_related(
            'tags',

            'domain_links__domain',
            'organization_links__organization',
        )
        .order_by('-created_at')
    )
    if request.user.is_authenticated: # solo muestra publicados y draft que sean tuyos
        datasources_qs = datasources_qs.filter(
            Q(status=DataSource.Status.PUBLISHED) |
            Q(status=DataSource.Status.DRAFT, created_by=request.user)
        )
    elif request.user.is_staff: # si es staff muestra todo
        # Podria ser que prohibamos publicar y solo crean draft y luego un 
        # admin publica, entonces el staff si ve drafts de otros usuarios
        # Solo no ve los eliminados ya que en teoria ya no hay registros, pero si los drafts de otros usuarios
        datasources_qs = datasources_qs.filter(~Q(status=DataSource.Status.DELETED))
    else:
        datasources_qs = datasources_qs.filter(status=DataSource.Status.PUBLISHED)

    # Filtro de texto
    # Déjalo como base; luego puedes ampliarlo a tags, organization, etc.
    if search:
        datasources_qs = datasources_qs.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    # Filtro por organización
    if code:
        datasources_qs = datasources_qs.filter(
            organization_links__organization__code=code
        )

    # Filtro por dominio
    if domain_code:
        datasources_qs = datasources_qs.filter(
            domain_links__domain__code=domain_code
        )

    # Filtro por formato
    # Aquí asumo que el formato podría estar en metadata["format"]
    # Ajusta esta línea según tu estructura real
    if format_value:
        datasources_qs = datasources_qs.filter(
            metadata__format__iexact=format_value
        )

    if status_value:
        datasources_qs = datasources_qs.filter(status=status_value)

    if visibility_level_code:
        datasources_qs = datasources_qs.filter(visibility_level__code=visibility_level_code)

    from core.utils.datasource_visibility import filter_visible_datasources
    datasources_qs = filter_visible_datasources(datasources_qs, request.user)

    # Evita duplicados por joins de organization/domain
    datasources_qs = datasources_qs.distinct()

    # Crea el paginador usando el queryset ya optimizado
    paginator = Paginator(datasources_qs, page_size)

    # Obtiene solo la página solicitada
    # page_ds contiene únicamente los registros de esa página,
    # no todos los datasources.
    page_ds = paginator.get_page(page_number)

    # organizations = Organization.objects.only("code", "name").all()
    data_domains = DataDomain.objects.only("code", "name","icon").all()

    if request.user.is_authenticated and request.user.is_staff:
        # Todo excepto lo eliminado
        datasource_status = [
            DataSource.Status.PUBLISHED,
            DataSource.Status.DRAFT,
            DataSource.Status.DISABLED,
            DataSource.Status.DEPRECATED,
        ]
    elif request.user.is_authenticated:
        # Si no es staff, solo mostrar opciones de estado relevantes
        datasource_status = [
            DataSource.Status.PUBLISHED,
            DataSource.Status.DRAFT,
        ]
    else:
        datasource_status = [DataSource.Status.PUBLISHED]

    pagination_params = request.GET.copy()
    pagination_params.pop("page", None)

    # Contexto enviado al template
    context = {
        "organization": organization,
        "parent_organization": organization.parent,
        "child_organizations": organization.children.all(),
        "datasources": page_ds,
        # Datos para filtros
        "data_domains": data_domains,
        "datasource_status": datasource_status,
        "visibility_levels": VisibilityLevel.objects.only("code", "name").all(),
        # activar filtros en el template
        "filter_search": True,
        "filter_datadomain": True,
        "filter_format": True,
        "filter_status": True,
        "filter_visibility_level": True,
        "filter_page_size": True,
        "destino": reverse("organization_details", kwargs={"code": code}),
        "pagination_query": pagination_params.urlencode(),
    }
    return render(request, "portal/site/organization/organization.html", context)

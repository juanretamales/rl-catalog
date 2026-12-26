from django.db.models import Q

from core.models import DataSource, DataSourceOrganization, DataSourceDomain, VisibilityLevel, DataSourceType
from core.models import DataDomain, Organization
from core.services.ai_governance_seed import MODEL_CARD_TEMPLATE_MD

def _get_datasource_form_context(request, datasource=None, selected_orgs=None, selected_domains=None):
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

    if datasource and datasource.pk and selected_orgs is None:
        selected_orgs = list(
            DataSourceOrganization.objects.filter(datasource=datasource)
            .values_list("organization__code", flat=True)
        )

    if datasource and datasource.pk and selected_domains is None:
        selected_domains = list(
            DataSourceDomain.objects.filter(datasource=datasource)
            .values_list("domain__code", flat=True)
        )

    has_active_owner = False
    if datasource and datasource.pk:
        from django.utils import timezone
        now = timezone.now()
        has_active_owner = datasource.responsibility_assignments.filter(
            role__code="DATA_OWNER",
            revoked_at__isnull=True,
            valid_from__lte=now
        ).filter(
            Q(valid_until__isnull=True) | Q(valid_until__gte=now)
        ).exists()


    return {
        "datasource": datasource,
        "organizations": Organization.objects.only("code", "name").all(),
        "data_domains": DataDomain.objects.only("code", "name", "icon").all(),
        "datasource_status": datasource_status,
        "datasource_type": DataSourceType.objects.only("id", "name", "icon", "code").all(),
        "visibility_levels": VisibilityLevel.objects.only("code", "name").all(),
        "datasource_organizations": selected_orgs or [],
        "datasource_data_domains": selected_domains or [],
        "has_active_owner": has_active_owner,
        "form_mode": "edit" if datasource and getattr(datasource, "id", None) else "create",
        "model_card_template_md": MODEL_CARD_TEMPLATE_MD,
    }


def can_edit_datasource(user, datasource):
    """
    Evalua si un usuario puede editar un DataSource puntual.

    Proposito:
    Mantener una regla explicita y reutilizable para evitar que los templates
    oculten botones sin que la vista valide realmente el permiso.

    Reglas actuales:
    - Staff: puede editar todo excepto DELETED.
    - Usuario autenticado no staff: puede editar solo sus propios DataSource
      mientras no esten DELETED.
    - Usuario anonimo: no puede editar.
    """
    if not user.is_authenticated:
        return False

    if datasource.status == DataSource.Status.DELETED:
        return False

    if user.is_staff:
        return True

    return datasource.created_by_id == user.id


def get_datasource_base_queryset():
    """
    Retorna el queryset base de DataSource con optimizaciones de carga.

    Este método NO aplica reglas de visibilidad ni filtros de negocio.
    Su única responsabilidad es preparar un queryset eficiente para ser
    reutilizado por otras funciones.

    Incluye:
    - select_related para relaciones FK de acceso frecuente
    - prefetch_related para relaciones M2M o reversas
    - orden descendente por fecha de creación

    Returns:
        QuerySet[DataSource]: queryset base optimizado.
    """
    return (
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


def apply_datasource_status_scope(queryset, user):
    """
    Aplica las reglas de alcance de estado de DataSource según el usuario.

    Reglas:
    - Staff:
        Puede ver todo excepto los DataSource con estado DELETED.
    - Usuario autenticado no staff:
        Puede ver:
            * todos los PUBLISHED
            * sus propios DRAFT
        No puede ver drafts de otros usuarios ni otros estados internos.
    - Usuario anónimo:
        Solo puede ver DataSource publicados.

    Args:
        queryset (QuerySet[DataSource]):
            QuerySet base sobre el cual aplicar el scope.
        user:
            Usuario autenticado o AnonymousUser.

    Returns:
        QuerySet[DataSource]: queryset restringido según visibilidad.
    """
    # Staff: ve todo menos eliminados.
    if user.is_staff:
        return queryset.exclude(status=DataSource.Status.DELETED)

    # Usuario autenticado: ve publicados + borradores propios.
    if user.is_authenticated:
        return queryset.filter(
            Q(status=DataSource.Status.PUBLISHED) |
            Q(status=DataSource.Status.DRAFT, created_by=user)
        )

    # Usuario anónimo: solo publicados.
    return queryset.filter(status=DataSource.Status.PUBLISHED)


def apply_datasource_filters(
    queryset,
    *,
    search=None,
    organization_code=None,
    domain_code=None,
    format_value=None,
    status_value=None,
    visibility_level_code=None,
):
    """
    Aplica filtros funcionales sobre un queryset de DataSource.

    Esta función asume que el queryset ya viene con el scope de visibilidad
    resuelto. Su responsabilidad es agregar filtros de búsqueda y navegación.

    Filtros soportados:
    - search:
        Busca texto parcial en name, description y content.
    - organization_code:
        Filtra por código de organización asociada.
    - domain_code:
        Filtra por código de dominio asociado.
    - format_value:
        Filtra por metadata["format"] de forma case-insensitive.
    - status_value:
        Filtra por estado exacto.
        OJO: esto no reemplaza el scope de visibilidad.
    - visibility_level_code:
        Filtra por código del nivel de visibilidad.

    Nota:
    Se utiliza distinct() al final para evitar duplicados provocados
    por joins hacia organizaciones, dominios o tags.

    Args:
        queryset (QuerySet[DataSource]):
            QuerySet sobre el cual aplicar los filtros.
        search (str | None):
            Texto libre para búsqueda.
        organization_code (str | None):
            Código de organización.
        domain_code (str | None):
            Código de dominio.
        format_value (str | None):
            Valor esperado de metadata["format"].
        status_value (str | None):
            Estado exacto del DataSource.
        visibility_level_code (str | None):
            Código del nivel de visibilidad.

    Returns:
        QuerySet[DataSource]: queryset filtrado.
    """
    # Búsqueda textual simple.
    if search:
        queryset = queryset.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search) |
            Q(content__icontains=search)
        )

    # Filtro por organización asociada.
    if organization_code:
        queryset = queryset.filter(
            organization_links__organization__code=organization_code
        )

    # Filtro por dominio asociado.
    if domain_code:
        queryset = queryset.filter(
            domain_links__domain__code=domain_code
        )

    # Filtro por formato almacenado dentro del JSON metadata.
    if format_value:
        queryset = queryset.filter(
            metadata__format__iexact=format_value
        )

    # Filtro por estado.
    # Este filtro debe usarse en conjunto con apply_datasource_status_scope.
    # Por ejemplo, un usuario normal no debería ver DISABLED aunque lo pida.
    if status_value:
        queryset = queryset.filter(status=status_value)

    # Filtro por nivel de visibilidad.
    if visibility_level_code:
        queryset = queryset.filter(
            visibility_level__code=visibility_level_code
        )

    # Evita duplicados por joins.
    return queryset.distinct()


def get_datasources_queryset(
    user,
    *,
    search=None,
    organization_code=None,
    domain_code=None,
    format_value=None,
    status_value=None,
    visibility_level_code=None,
):
    """
    Construye el queryset final de DataSource listo para usar en listados.

    Esta función actúa como orquestador:
    1. Obtiene el queryset base optimizado
    2. Aplica el scope de visibilidad según el usuario
    3. Aplica los filtros funcionales solicitados

    Args:
        user:
            Usuario actual.
        search (str | None):
            Texto libre para búsqueda.
        organization_code (str | None):
            Código de organización.
        domain_code (str | None):
            Código de dominio.
        format_value (str | None):
            Formato en metadata["format"].
        status_value (str | None):
            Estado solicitado.
        visibility_level_code (str | None):
            Código del nivel de visibilidad.

    Returns:
        QuerySet[DataSource]: queryset final listo para la vista o serializer.
    """
    queryset = get_datasource_base_queryset()
    queryset = apply_datasource_status_scope(queryset, user)

    from core.utils.datasource_visibility import filter_visible_datasources
    queryset = filter_visible_datasources(queryset, user)

    queryset = apply_datasource_filters(
        queryset,
        search=search,
        organization_code=organization_code,
        domain_code=domain_code,
        format_value=format_value,
        status_value=status_value,
        visibility_level_code=visibility_level_code,
    )
    return queryset


def get_allowed_datasource_statuses(user):
    """
    Retorna la lista de estados que deberían mostrarse en la UI
    según el tipo de usuario.

    Importante:
    Esta función NO controla seguridad ni acceso real a datos.
    Solo sirve para poblar selects, filtros, formularios o badges.

    Reglas:
    - Staff:
        Puede seleccionar/ver estados internos administrativos.
    - Usuario autenticado:
        Puede trabajar con PUBLISHED y DRAFT.
    - Usuario anónimo:
        Solo debería ver PUBLISHED.

    Args:
        user:
            Usuario actual.

    Returns:
        list[str]: lista de estados permitidos para la interfaz.
    """
    if user.is_staff:
        return [
            DataSource.Status.PUBLISHED,
            DataSource.Status.DRAFT,
            DataSource.Status.DISABLED,
            DataSource.Status.DEPRECATED,
        ]

    if user.is_authenticated:
        return [
            DataSource.Status.PUBLISHED,
            DataSource.Status.DRAFT,
        ]

    return [DataSource.Status.PUBLISHED]


def get_datasource_selected_organizations(datasource):
    """
    Retorna los códigos de organizaciones asociadas a un DataSource.

    Esta función es útil para:
    - formularios de edición
    - checkboxes preseleccionados
    - contexto de templates
    - serializers que necesiten exponer la selección actual

    Args:
        datasource (DataSource | None):
            Instancia del DataSource. Si es None, retorna lista vacía.

    Returns:
        list[str]: lista de códigos de organización.
    """
    if not datasource:
        return []

    return list(
        DataSourceOrganization.objects
        .filter(datasource=datasource)
        .values_list("organization__code", flat=True)
    )


def get_datasource_selected_domains(datasource):
    """
    Retorna los códigos de dominios asociados a un DataSource.

    Esta función es útil para:
    - formularios de edición
    - checkboxes preseleccionados
    - contexto de templates
    - serializers que necesiten exponer la selección actual

    Args:
        datasource (DataSource | None):
            Instancia del DataSource. Si es None, retorna lista vacía.

    Returns:
        list[str]: lista de códigos de dominio.
    """
    if not datasource:
        return []

    return list(
        DataSourceDomain.objects
        .filter(datasource=datasource)
        .values_list("domain__code", flat=True)
    )


def get_datasource_context(request, datasource=None, selected_orgs=None, selected_domains=None):
    """
    Construye un contexto auxiliar para vistas o templates relacionadas
    con DataSource.

    Esta función NO arma el listado principal de DataSource. Su foco está en:
    - exponer estados permitidos para la UI
    - resolver organizaciones seleccionadas
    - resolver dominios seleccionados
    - mantener disponible el objeto datasource actual

    Comportamiento:
    - Si se recibe `datasource` y no se informan `selected_orgs`,
      se calculan automáticamente desde la base de datos.
    - Si se recibe `datasource` y no se informan `selected_domains`,
      se calculan automáticamente desde la base de datos.
    - Si `selected_orgs` o `selected_domains` vienen explícitos,
      se respetan esos valores.

    Args:
        request:
            Request actual.
        datasource (DataSource | None):
            DataSource actual de la vista.
        selected_orgs (list[str] | None):
            Organizaciones seleccionadas manualmente.
        selected_domains (list[str] | None):
            Dominios seleccionados manualmente.

    Returns:
        dict: contexto listo para usar en template o vista.
    """
    if datasource and selected_orgs is None:
        selected_orgs = get_datasource_selected_organizations(datasource)

    if datasource and selected_domains is None:
        selected_domains = get_datasource_selected_domains(datasource)

    return {
        "datasource": datasource,
        "datasource_status": get_allowed_datasource_statuses(request.user),
        "selected_orgs": selected_orgs or [],
        "selected_domains": selected_domains or [],
    }

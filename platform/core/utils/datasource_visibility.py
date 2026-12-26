from django.db.models import Q
from django.utils import timezone
from core.models.userOrganizationMembership import UserOrganizationMembership

def has_active_datasource_responsibility(user, datasource):
    if user.is_anonymous:
        return False
    now = timezone.now()
    from core.models.dataSourceResponsibilityAssignment import DataSourceResponsibilityAssignment
    return DataSourceResponsibilityAssignment.objects.filter(
        user=user,
        datasource=datasource,
        revoked_at__isnull=True,
        valid_from__lte=now
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=now)
    ).exists()

def has_active_datasource_permission(user, datasource):
    if user.is_anonymous:
        return False
    now = timezone.now()
    from core.models.dataSourcePermissionGrant import DataSourcePermissionGrant
    return DataSourcePermissionGrant.objects.filter(
        subject_user=user,
        datasource=datasource,
        status=DataSourcePermissionGrant.Status.ACTIVE,
        permission__in=[DataSourcePermissionGrant.Permission.WRITE, DataSourcePermissionGrant.Permission.ADMIN],
        valid_from__lte=now
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=now)
    ).exists()

def can_view_rsi_datasource(user, datasource):
    if user.is_anonymous:
        return False
    if user.is_staff or user.is_superuser:
        return True
    return has_active_datasource_responsibility(user, datasource) or has_active_datasource_permission(user, datasource)

def can_view_res_datasource(user, datasource):
    if user.is_anonymous:
        return False
    if user.is_staff or user.is_superuser:
        return True
    now = timezone.now()
    from core.models.dataSourcePermissionGrant import DataSourcePermissionGrant
    
    # Check direct user grant
    has_direct_grant = DataSourcePermissionGrant.objects.filter(
        subject_user=user,
        datasource=datasource,
        status=DataSourcePermissionGrant.Status.ACTIVE,
        valid_from__lte=now
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=now)
    ).exists()
    
    if has_direct_grant:
        return True
        
    # Check group grant
    today = now.date()
    from core.models.accessGroupMember import AccessGroupMember
    active_groups = AccessGroupMember.objects.filter(
        user=user,
        status=AccessGroupMember.Status.ACTIVE,
        valid_from__lte=today
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=today)
    ).values_list('group_id', flat=True)
    
    return DataSourcePermissionGrant.objects.filter(
        subject_group_id__in=active_groups,
        datasource=datasource,
        status=DataSourcePermissionGrant.Status.ACTIVE,
        valid_from__lte=now
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=now)
    ).exists()

def filter_visible_datasources(queryset, user):
    """
    Filtra el queryset de DataSource según VisibilityLevel y los permisos del usuario
    usando subconsultas EXISTS (evita multiplicación de filas por LEFT OUTER JOIN y DISTINCT).
    """
    if user.is_authenticated and (user.is_staff or user.is_superuser):
        return queryset

    if user.is_anonymous:
        return queryset.filter(
            Q(visibility_level__code="PUB") | Q(visibility_level__isnull=True)
        )

    from django.db.models import Exists, OuterRef
    from core.models.accessGroupMember import AccessGroupMember
    from core.models.dataSourceOrganization import DataSourceOrganization
    from core.models.dataSourcePermissionGrant import DataSourcePermissionGrant
    from core.models.dataSourceResponsibilityAssignment import DataSourceResponsibilityAssignment

    today = timezone.now().date()
    now = timezone.now()

    user_orgs = UserOrganizationMembership.objects.filter(
        user=user,
        status="ACTIVE",
    ).filter(
        Q(valid_from__isnull=True) | Q(valid_from__lte=today)
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=today)
    ).values_list("organization_id", flat=True)

    active_groups = AccessGroupMember.objects.filter(
        user=user,
        status=AccessGroupMember.Status.ACTIVE,
        valid_from__lte=today,
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=today)
    ).values_list("group_id", flat=True)

    ior_exists = Exists(
        DataSourceOrganization.objects.filter(
            datasource_id=OuterRef("pk"),
            organization_id__in=user_orgs,
        )
    )

    rsi_resp_exists = Exists(
        DataSourceResponsibilityAssignment.objects.filter(
            datasource_id=OuterRef("pk"),
            user=user,
            revoked_at__isnull=True,
            valid_from__lte=now,
        ).filter(Q(valid_until__isnull=True) | Q(valid_until__gte=now))
    )

    rsi_perm_exists = Exists(
        DataSourcePermissionGrant.objects.filter(
            datasource_id=OuterRef("pk"),
            subject_user=user,
            status=DataSourcePermissionGrant.Status.ACTIVE,
            permission__in=[
                DataSourcePermissionGrant.Permission.WRITE,
                DataSourcePermissionGrant.Permission.ADMIN,
            ],
            valid_from__lte=now,
        ).filter(Q(valid_until__isnull=True) | Q(valid_until__gte=now))
    )

    res_perm_exists = Exists(
        DataSourcePermissionGrant.objects.filter(
            datasource_id=OuterRef("pk"),
            status=DataSourcePermissionGrant.Status.ACTIVE,
            valid_from__lte=now,
        )
        .filter(Q(subject_user=user) | Q(subject_group_id__in=active_groups))
        .filter(Q(valid_until__isnull=True) | Q(valid_until__gte=now))
    )

    return queryset.filter(
        Q(visibility_level__code__in=["PUB", "INT"])
        | Q(visibility_level__isnull=True)
        | (Q(visibility_level__code="IOR") & ior_exists)
        | (Q(visibility_level__code="RSI") & (rsi_resp_exists | rsi_perm_exists))
        | (Q(visibility_level__code="RES") & res_perm_exists)
    )

def can_view_datasource(user, datasource):
    """
    Indica si un usuario puede ver un DataSource específico.
    Usado para validaciones directas (ej: detail view).
    """
    if user.is_authenticated and (user.is_staff or user.is_superuser):
        return True

    vl_code = datasource.visibility_level.code if datasource.visibility_level else "PUB"

    if user.is_anonymous:
        return vl_code == "PUB"

    if vl_code in ["PUB", "INT"]:
        return True

    if vl_code == "IOR":
        today = timezone.now().date()
        user_orgs = UserOrganizationMembership.objects.filter(
            user=user,
            status="ACTIVE"
        ).filter(
            Q(valid_from__isnull=True) | Q(valid_from__lte=today)
        ).filter(
            Q(valid_until__isnull=True) | Q(valid_until__gte=today)
        ).values_list('organization_id', flat=True)
        return datasource.organization_links.filter(organization_id__in=user_orgs).exists()

    if vl_code == "RSI":
        return can_view_rsi_datasource(user, datasource)

    if vl_code == "RES":
        return can_view_res_datasource(user, datasource)

    # Fail-closed para niveles desconocidos
    return False

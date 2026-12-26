from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.db.models import Q

from core.models import DataSource, DataSourcePermissionGrant
from core.utils.datasource_visibility import can_view_datasource

def site_datasource_permissions_view(request, code):
    datasource = get_object_or_404(
        DataSource.objects.select_related("data_source_type", "visibility_level"),
        code=code
    )

    if not can_view_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html", status=404)

    now = timezone.now()

    # Get active permissions for the user
    user_grants = []
    if request.user.is_authenticated:
        # Check direct user grants
        direct_grants = DataSourcePermissionGrant.objects.filter(
            datasource=datasource,
            subject_user=request.user,
            status=DataSourcePermissionGrant.Status.ACTIVE,
            valid_from__lte=now
        ).filter(
            Q(valid_until__isnull=True) | Q(valid_until__gte=now)
        ).select_related("granted_by")

        # Check group grants
        user_groups = request.user.access_groups.all() if hasattr(request.user, "access_groups") else []
        group_grants = []
        if user_groups:
            group_grants = DataSourcePermissionGrant.objects.filter(
                datasource=datasource,
                subject_group__in=user_groups,
                status=DataSourcePermissionGrant.Status.ACTIVE,
                valid_from__lte=now
            ).filter(
                Q(valid_until__isnull=True) | Q(valid_until__gte=now)
            ).select_related("subject_group", "granted_by")

        user_grants = list(direct_grants) + list(group_grants)

    # Get active assignments for contacting owners
    active_assignments = datasource.responsibility_assignments.filter(
        revoked_at__isnull=True,
        valid_from__lte=now
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=now)
    ).select_related("user", "role").order_by("role__name", "user__username")

    context = {
        "datasource": datasource,
        "user_grants": user_grants,
        "assignments": active_assignments,
        "tab": "permissions", # For matching the template tab
    }

    return render(request, "portal/site/catalog/site_datasource_permissions.html", context)

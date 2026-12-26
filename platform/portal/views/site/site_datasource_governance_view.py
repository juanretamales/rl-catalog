from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.db.models import Q

from core.models import DataSource
from core.utils.datasource_visibility import can_view_datasource

def site_datasource_governance_view(request, code):
    datasource = get_object_or_404(
        DataSource.objects.select_related("data_source_type", "visibility_level"),
        code=code
    )

    if not can_view_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html", status=404)

    now = timezone.now()
    active_assignments = datasource.responsibility_assignments.filter(
        revoked_at__isnull=True,
        valid_from__lte=now
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=now)
    ).select_related("user", "role").order_by("role__name", "user__username")

    context = {
        "datasource": datasource,
        "assignments": active_assignments,
        "tab": "governance",
    }

    return render(request, "portal/site/catalog/site_datasource_governance.html", context)

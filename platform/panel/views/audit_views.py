from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render
from core.models import DataSourceAccessEvent, DataSourcePermissionEvent

@user_passes_test(lambda u: u.is_staff)
def panel_audit_access_view(request):
    items = DataSourceAccessEvent.objects.select_related(
        "datasource", "user"
    ).order_by("-timestamp")[:100]  # Limitar a los últimos 100 para no sobrecargar
    
    return render(request, "panel/access/audit_access_list.html", {"items": items})

@user_passes_test(lambda u: u.is_staff)
def panel_audit_permissions_view(request):
    items = DataSourcePermissionEvent.objects.select_related(
        "grant__datasource", "grant__subject_user", "grant__subject_group", "actor"
    ).order_by("-timestamp")[:100]  # Limitar a los últimos 100 para no sobrecargar
    
    return render(request, "panel/access/audit_permissions_list.html", {"items": items})

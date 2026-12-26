from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db import transaction
from core.models import DataSource, DataSourceProbeUser, User
from core.utils.probe_client import ProbeClient, ProbeClientError, extract_probe_users
from core.utils import can_edit_datasource
from core.utils.user_mapping_utils import suggest_user_mapping

def panel_datasource_probe_users_view(request, code):
    """
    ES:
    Vista para administrar y mapear los usuarios reportados por el probe
    para un DataSource específico.
    """
    datasource = get_object_or_404(DataSource, code=code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    # Validar si tiene link al probe
    probe_link = getattr(datasource, 'probe_link', None)
    if not probe_link:
        messages.error(request, "Este DataSource no está vinculado a ningún Probe Node.")
        return redirect("panel_datasource_detail", code=datasource.code)

    # 1. Sincronizar (fetch) desde el probe si es GET
    if request.method == "GET" and not request.GET.get('suggest'):
        try:
            client = ProbeClient(probe_link.probe_node.code)
            # Solicitamos solo el recurso 'users'
            response = client.query(target=probe_link.probe_target, resources=['users'])
            
            probe_users_data = extract_probe_users(response)
            
            with transaction.atomic():
                # Marcar temporalmente todos como inactivos, para luego activar los que vengan
                DataSourceProbeUser.objects.filter(datasource=datasource).update(is_active=False)
                
                for pu_data in probe_users_data:
                    username = pu_data.get('username')
                    if username:
                        obj, created = DataSourceProbeUser.objects.get_or_create(
                            datasource=datasource,
                            probe_username=username,
                            defaults={'is_active': True}
                        )
                        if not created:
                            obj.is_active = True
                            obj.save()
            
            messages.success(request, f"Se han sincronizado {len(probe_users_data)} usuarios desde el probe.")
        except ProbeClientError as e:
            messages.error(request, f"Error al consultar el probe: {e}")
        except Exception as e:
            messages.error(request, f"Error inesperado al sincronizar usuarios: {e}")

    # 2. Manejo de POST (Sugerir o Guardar Asignaciones)
    suggestions = {}
    suggest_format = ""
    
    if request.method == "POST":
        action = request.POST.get("action")
        
        if action == "suggest":
            suggest_format = request.POST.get("suggest_format", "").strip()
            if suggest_format:
                probe_users_list = DataSourceProbeUser.objects.filter(datasource=datasource)
                # Obtenemos usuarios de RL Catalog. Idealmente solo activos
                rl_users = list(User.objects.filter(is_active=True))
                suggestions = suggest_user_mapping(probe_users_list, rl_users, suggest_format)
                messages.info(request, f"Se generaron {len(suggestions)} sugerencias de mapeo.")
            else:
                messages.warning(request, "Debe ingresar un formato de sugerencia.")
                
        elif action == "save_mappings":
            # Procesamos todos los selects de usuarios en el form
            updates = 0
            with transaction.atomic():
                for key, value in request.POST.items():
                    if key.startswith("user_mapping_") and value:
                        probe_user_id = key.replace("user_mapping_", "")
                        try:
                            pu = DataSourceProbeUser.objects.get(id=probe_user_id, datasource=datasource)
                            if value == "none":
                                pu.user = None
                            else:
                                pu.user_id = value
                            pu.save()
                            updates += 1
                        except DataSourceProbeUser.DoesNotExist:
                            pass
            messages.success(request, f"Se actualizaron {updates} asignaciones de usuarios.")
            return redirect("panel_datasource_probe_users", code=datasource.code)

    # 3. Preparar contexto para la vista
    probe_users = DataSourceProbeUser.objects.filter(datasource=datasource).select_related('user').order_by('probe_username')
    rl_users = User.objects.filter(is_active=True).order_by('username')
    
    # Aplicar sugerencias al queryset (como atributo temporal para el template)
    if suggestions:
        for pu in probe_users:
            if pu.probe_username in suggestions:
                pu.suggested_user_id = suggestions[pu.probe_username]

    context = {
        "datasource": datasource,
        "tab": "probe_users",
        "form_mode": "edit",
        "probe_users": probe_users,
        "rl_users": rl_users,
        "suggest_format": suggest_format,
    }
    
    return render(request, "panel/catalog/datasource_probe_users.html", context)

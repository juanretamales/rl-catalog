import json
import requests
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Q
from django.http import JsonResponse
from core.utils.probe_client import ProbeClient, ProbeClientError
from core.services.datasource.probe_import import ImportProbeCatalogService
from core.services.probe_enrollment import generate_enrollment_token

def validate_probe_health(base_url):
    try:
        url = f"{base_url.rstrip('/')}/v1/health/ready"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        return True, "Probe is ready"
    except Exception as e:
        return False, str(e)

from core.models.rlProbeNode import RLProbeNode

def is_admin(user):
    return user.is_authenticated and (user.is_superuser or user.is_staff)

@user_passes_test(is_admin)
def panel_probenodes_view(request):
    page_number = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))
    search = request.GET.get("search", "").strip()

    qs = RLProbeNode.objects.all().order_by('name')

    if search:
        qs = qs.filter(
            Q(name__icontains=search) |
            Q(code__icontains=search) |
            Q(probe_id__icontains=search)
        )

    paginator = Paginator(qs, page_size)
    page_obj = paginator.get_page(page_number)

    context = {
        "nodes": page_obj,
        "search": search,
        "filter_search": True,
        "filter_page_size": True,
    }
    # Note: Using portal/panel/... path to match legacy/current template layout
    return render(request, 'panel/probenodes/probenodes.html', context)


@user_passes_test(is_admin)
def panel_probenode_create_view(request):
    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        name = request.POST.get('name', '').strip()
        base_url = request.POST.get('base_url', '').strip()
        probe_id = request.POST.get('probe_id', '').strip()
        key_id = request.POST.get('key_id', '').strip()
        status = request.POST.get('status', RLProbeNode.Status.ACTIVE)

        errors = []
        if not code: errors.append("El código es obligatorio.")
        if RLProbeNode.objects.filter(code=code).exists():
            errors.append("El código ya existe.")
        if not name: errors.append("El nombre es obligatorio.")
        if not base_url: errors.append("La URL base es obligatoria.")
        if not probe_id: errors.append("El Probe ID es obligatorio.")
        if not key_id: errors.append("El Key ID es obligatorio.")

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, 'panel/probenodes/probenode_form.html', {
                'form_mode': 'create',
                'code': code, 'name': name, 'base_url': base_url, 
                'probe_id': probe_id, 'key_id': key_id, 'status': status
            })

        is_healthy, health_msg = validate_probe_health(base_url)
        if not is_healthy:
            messages.error(request, f"No se puede contactar al Probe en {base_url}. Detalles: {health_msg}")
            return render(request, 'panel/probenodes/probenode_form.html', {
                'form_mode': 'create',
                'code': code, 'name': name, 'base_url': base_url, 
                'probe_id': probe_id, 'key_id': key_id, 'status': status
            })

        try:
            RLProbeNode.objects.create(
                code=code, name=name, base_url=base_url,
                probe_id=probe_id, key_id=key_id, status=status,
                created_by=request.user
            )
            messages.success(request, 'RL Probe registrado correctamente.')
            return redirect('panel_probenodes')
        except Exception as e:
            messages.error(request, f'Error al registrar el probe: {e}')
            
    return render(request, 'panel/probenodes/probenode_form.html', {'form_mode': 'create', 'status': RLProbeNode.Status.ACTIVE})


@user_passes_test(is_admin)
def panel_probenode_edit_view(request, node_id):
    node = get_object_or_404(RLProbeNode, id=node_id)

    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        name = request.POST.get('name', '').strip()
        base_url = request.POST.get('base_url', '').strip()
        probe_id = request.POST.get('probe_id', '').strip()
        key_id = request.POST.get('key_id', '').strip()
        status = request.POST.get('status', node.status)

        errors = []
        if not code: errors.append("El código es obligatorio.")
        if RLProbeNode.objects.filter(code=code).exclude(id=node.id).exists():
            errors.append("El código ya existe.")
        if not name: errors.append("El nombre es obligatorio.")
        if not base_url: errors.append("La URL base es obligatoria.")
        if not probe_id: errors.append("El Probe ID es obligatorio.")
        if not key_id: errors.append("El Key ID es obligatorio.")

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, 'panel/probenodes/probenode_form.html', {
                'form_mode': 'edit', 'node': node,
                'code': code, 'name': name, 'base_url': base_url, 
                'probe_id': probe_id, 'key_id': key_id, 'status': status
            })

        is_healthy, health_msg = validate_probe_health(base_url)
        if not is_healthy:
            messages.error(request, f"No se puede contactar al Probe en {base_url}. Detalles: {health_msg}")
            return render(request, 'panel/probenodes/probenode_form.html', {
                'form_mode': 'edit', 'node': node,
                'code': code, 'name': name, 'base_url': base_url, 
                'probe_id': probe_id, 'key_id': key_id, 'status': status
            })

        try:
            node.code = code
            node.name = name
            node.base_url = base_url
            node.probe_id = probe_id
            node.key_id = key_id
            node.status = status
            node.save()
            
            messages.success(request, 'RL Probe actualizado correctamente.')
            return redirect('panel_probenodes')
        except Exception as e:
            messages.error(request, f'Error al actualizar el probe: {e}')

    return render(request, 'panel/probenodes/probenode_form.html', {
        'form_mode': 'edit',
        'node': node,
        'code': node.code,
        'name': node.name,
        'base_url': node.base_url,
        'probe_id': node.probe_id,
        'key_id': node.key_id,
        'status': node.status
    })

@user_passes_test(is_admin)
def panel_probenode_delete_view(request, node_id):
    node = get_object_or_404(RLProbeNode, id=node_id)
    if request.method == 'POST':
        try:
            node.delete()
            messages.success(request, 'Probe eliminado correctamente.')
            return redirect('panel_probenodes')
        except Exception as e:
            messages.error(request, f'Error al eliminar el probe: {e}')
            return redirect('panel_probenodes')

    return render(request, 'panel/probenodes/probenode_confirm_delete.html', {'node': node})

@user_passes_test(is_admin)
def panel_probenode_health_check_view(request, node_id):
    node = get_object_or_404(RLProbeNode, id=node_id)
    is_healthy, health_msg = validate_probe_health(node.base_url)
    if is_healthy:
        messages.success(request, f'Health check exitoso para {node.name}.')
    else:
        messages.error(request, f'Health check falló para {node.name}: {health_msg}')
    return redirect('panel_probenodes')

@user_passes_test(is_admin)
def panel_probenode_explore_view(request, node_id):
    node = get_object_or_404(RLProbeNode, id=node_id)
    
    targets = []
    error_msg = None
    try:
        client = ProbeClient(node.code)
        resp = client.get_targets()
        targets = resp.get("targets", [])
    except Exception as e:
        error_msg = f"Error al obtener targets: {str(e)}"
        
    context = {
        'node': node,
        'targets': targets,
        'error_msg': error_msg
    }
    return render(request, 'panel/probenodes/probenode_explore.html', context)

@user_passes_test(is_admin)
def panel_probenode_explore_target_api(request, node_id, target_name):
    node = get_object_or_404(RLProbeNode, id=node_id)
    
    try:
        client = ProbeClient(node.code)
        # Pedimos solo structures para armar el arbol, podríamos pedir fields y stats despues o aquí
        resp = client.query(target_name, ["structures"])
        
        catalog = resp.get("results", {}).get("catalog", {})
        return JsonResponse({"status": "success", "catalog": catalog})
    except ProbeClientError as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)


@user_passes_test(is_admin)
def panel_probenode_import_database_api(request, node_id, target_name):
    """
    Importa o sincroniza todo el catálogo o una base de datos específica desde RL Probe.
    Crea o actualiza DataSources (DB, Esquemas, Tablas/Vistas), registra DataSourceProbeLink,
    sincroniza columnas/campos con descripciones y tipos, e infiere linaje por Foreign Keys si se solicita.
    """
    if request.method != 'POST':
        return JsonResponse({"status": "error", "message": "Método no permitido. Use POST."}, status=405)

    node = get_object_or_404(RLProbeNode, id=node_id)

    try:
        if request.content_type == 'application/json':
            payload = json.loads(request.body or '{}')
        else:
            payload = request.POST

        import_lineage = payload.get("import_lineage", True)
        if isinstance(import_lineage, str):
            import_lineage = import_lineage.lower() in ("true", "1", "yes", "on")

        target_scope = payload.get("database") or payload.get("target_scope") or None
        if target_scope in ("", "all"):
            target_scope = None

        client = ProbeClient(node.code)
        resp = client.query(target_name, ["structures", "fields", "statistics"])
        catalog = resp.get("results", {}).get("catalog", {})

        if not catalog:
            return JsonResponse({
                "status": "error",
                "message": f"El target '{target_name}' no retornó catálogo o estructuras desde RL Probe."
            }, status=400)

        connector = (payload.get("connector") or "").strip().lower() or None
        if not connector:
            try:
                targets_resp = client.get_targets()
                for t in targets_resp.get("targets", []):
                    if isinstance(t, dict) and t.get("id") == target_name:
                        connector = (t.get("connector") or "").strip().lower() or None
                        break
            except Exception:
                connector = None

        service = ImportProbeCatalogService()
        stats = service.import_catalog(
            node=node,
            target_name=target_name,
            catalog=catalog,
            user=request.user,
            import_lineage=import_lineage,
            target_scope=target_scope,
            connector=connector,
        )

        return JsonResponse({
            "status": "success",
            "message": "Catálogo importado y sincronizado exitosamente.",
            "stats": stats
        })
    except ProbeClientError as e:
        return JsonResponse({"status": "error", "message": f"Error comunicando con Probe: {str(e)}"}, status=400)
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)


@user_passes_test(is_admin)
def panel_probenode_generate_enrollment_token_view(request):
    """
    Genera un token efímero de un solo uso (`rlp_enroll_...`) para vincular
    un nuevo RL Probe mediante `rl-probe enroll`.
    El token en claro se entrega una única vez en la respuesta.
    """
    wants_json = (
        request.headers.get("X-Requested-With") == "XMLHttpRequest"
        or request.content_type == "application/json"
        or "application/json" in (request.headers.get("Accept") or "")
    )

    if request.method != "POST":
        if wants_json:
            return JsonResponse(
                {"status": "error", "message": "Método no permitido. Use POST."},
                status=405,
            )
        return redirect("panel_probenodes")

    if request.content_type == "application/json":
        try:
            payload = json.loads(request.body or "{}")
        except json.JSONDecodeError:
            payload = {}
        label = (payload.get("label") or "").strip()
    else:
        label = (request.POST.get("label") or "").strip()

    token_obj, raw_token = generate_enrollment_token(
        created_by=request.user,
        label=label,
    )
    rl_url = request.build_absolute_uri("/").rstrip("/")
    cli_command = (
        f"rl-probe enroll "
        f"--rl-url {rl_url} "
        f"--token {raw_token} "
        f"--config /etc/rl-probe/config.yaml"
    )

    if wants_json:
        return JsonResponse(
            {
                "status": "success",
                "token": raw_token,
                "label": token_obj.label,
                "expires_at": token_obj.expires_at.isoformat(),
                "cli_command": cli_command,
            }
        )

    page_number = int(request.GET.get("page", 1))
    page_size = int(request.GET.get("page_size", 10))
    search = request.GET.get("search", "").strip()
    qs = RLProbeNode.objects.all().order_by("name")
    if search:
        qs = qs.filter(
            Q(name__icontains=search)
            | Q(code__icontains=search)
            | Q(probe_id__icontains=search)
        )
    paginator = Paginator(qs, page_size)
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "panel/probenodes/probenodes.html",
        {
            "nodes": page_obj,
            "search": search,
            "filter_search": True,
            "filter_page_size": True,
            "enrollment_token": raw_token,
            "enrollment_label": token_obj.label,
            "enrollment_expires_at": token_obj.expires_at,
            "enrollment_cli_command": cli_command,
        },
    )

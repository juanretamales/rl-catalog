import json
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from core.models import DataSource, Artifact, DataSourceRelation
from core.utils.lineage import get_global_lineage_graph
from core.utils.panel_permissions import can_access_panel

@login_required
def panel_lineage_global_view(request):
    """
    ES: Renderiza la vista global interactiva de linaje del catálogo (Panel - Editable).
    EN: Renders the global interactive lineage view of the catalog (Panel - Editable).
    """
    if not can_access_panel(request.user):
        return redirect("inicio")
    graph_data = get_global_lineage_graph(request.user)
    context = {
        "lineage_data_json": json.dumps(graph_data)
    }
    return render(request, "panel/lineage/panel_lineage_global.html", context)

@login_required
@require_POST
def panel_lineage_save_edge_view(request):
    """
    ES: Guarda una nueva conexión generada desde el editor visual de VueFlow.
    EN: Saves a new edge generated from the VueFlow visual editor.
    """
    if not can_access_panel(request.user):
        return JsonResponse({'success': False, 'error': 'Acceso denegado.'}, status=403)
    try:
        data = json.loads(request.body)
        source_id = data.get('source')
        target_id = data.get('target')
        
        if not source_id or not target_id:
            return JsonResponse({'success': False, 'error': 'Faltan source o target'}, status=400)
            
        is_source_ds = source_id.startswith('ds-')
        is_target_ds = target_id.startswith('ds-')
        is_source_art = source_id.startswith('art-')
        is_target_art = target_id.startswith('art-')
        
        # Validaciones de reglas de negocio
        if is_source_art and is_target_art:
            return JsonResponse({'success': False, 'error': 'No se pueden conectar dos artefactos directamente. Usa un DataSource intermedio.'}, status=400)
            
        # Parse IDs reales cortando el prefijo
        real_source_id = source_id[3:] if is_source_ds else (source_id[4:] if is_source_art else source_id)
        real_target_id = target_id[3:] if is_target_ds else (target_id[4:] if is_target_art else target_id)
        
        try:
            if is_source_ds and is_target_ds:
                # DataSource -> DataSource = DataSourceRelation
                ds_source = DataSource.objects.get(code=real_source_id)
                ds_target = DataSource.objects.get(code=real_target_id)
                
                # Evitar duplicados
                relation, created = DataSourceRelation.objects.get_or_create(
                    from_datasource=ds_source,
                    to_datasource=ds_target,
                    defaults={
                        'relation_type': DataSourceRelation.RelationType.RELATED,
                        'lineage_type': DataSourceRelation.LineageType.DEPENDS_ON,
                        'lineage_confidence': DataSourceRelation.LineageConfidence.MANUAL,
                        'created_by': request.user
                    }
                )
                if created:
                    return JsonResponse({'success': True, 'message': 'Relación DataSource -> DataSource creada.'})
                else:
                    return JsonResponse({'success': False, 'error': 'La relación ya existe.'}, status=400)
                    
            elif is_source_ds and is_target_art:
                # DataSource -> Artifact = Artifact Input
                ds_source = DataSource.objects.get(code=real_source_id)
                art_target = Artifact.objects.get(id=int(real_target_id))
                art_target.inputs.add(ds_source)
                return JsonResponse({'success': True, 'message': 'Input agregado al Artefacto.'})
                
            elif is_source_art and is_target_ds:
                # Artifact -> DataSource = Artifact Output
                art_source = Artifact.objects.get(id=int(real_source_id))
                ds_target = DataSource.objects.get(code=real_target_id)
                art_source.outputs.add(ds_target)
                return JsonResponse({'success': True, 'message': 'Output agregado al Artefacto.'})
                
            else:
                return JsonResponse({'success': False, 'error': 'Conexión no soportada.'}, status=400)
        
        except ValueError as ve:
            return JsonResponse({'success': False, 'error': f'ID inválido. {str(ve)}'}, status=400)
        except (DataSource.DoesNotExist, Artifact.DoesNotExist):
            return JsonResponse({'success': False, 'error': 'No se encontró el elemento.'}, status=404)
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@login_required
@require_POST
def panel_lineage_delete_edge_view(request):
    """
    ES: Elimina una conexión existente desde el editor visual.
    EN: Deletes an existing edge from the visual editor.
    """
    if not can_access_panel(request.user):
        return JsonResponse({'success': False, 'error': 'Acceso denegado.'}, status=403)
    try:
        data = json.loads(request.body)
        source_id = data.get('source')
        target_id = data.get('target')
        
        if not source_id or not target_id:
            return JsonResponse({'success': False, 'error': 'Faltan source o target'}, status=400)
            
        is_source_ds = source_id.startswith('ds-')
        is_target_ds = target_id.startswith('ds-')
        is_source_art = source_id.startswith('art-')
        is_target_art = target_id.startswith('art-')
        
        real_source_id = source_id[3:] if is_source_ds else (source_id[4:] if is_source_art else source_id)
        real_target_id = target_id[3:] if is_target_ds else (target_id[4:] if is_target_art else target_id)
        
        try:
            if is_source_ds and is_target_ds:
                ds_source = DataSource.objects.get(code=real_source_id)
                ds_target = DataSource.objects.get(code=real_target_id)
                # Borrar relación
                DataSourceRelation.objects.filter(
                    from_datasource=ds_source,
                    to_datasource=ds_target
                ).delete()
                return JsonResponse({'success': True, 'message': 'Relación eliminada.'})
                
            elif is_source_ds and is_target_art:
                ds_source = DataSource.objects.get(code=real_source_id)
                art_target = Artifact.objects.get(id=int(real_target_id))
                art_target.inputs.remove(ds_source)
                return JsonResponse({'success': True, 'message': 'Input removido del Artefacto.'})
                
            elif is_source_art and is_target_ds:
                art_source = Artifact.objects.get(id=int(real_source_id))
                ds_target = DataSource.objects.get(code=real_target_id)
                art_source.outputs.remove(ds_target)
                return JsonResponse({'success': True, 'message': 'Output removido del Artefacto.'})
                
            else:
                return JsonResponse({'success': False, 'error': 'Tipo de conexión no soportada.'}, status=400)
                
        except ValueError as ve:
            return JsonResponse({'success': False, 'error': f'ID inválido. {str(ve)}'}, status=400)
        except (DataSource.DoesNotExist, Artifact.DoesNotExist):
            return JsonResponse({'success': False, 'error': 'No se encontró el elemento.'}, status=404)
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.http import FileResponse, Http404

from core.models import DataSource, VisibilityLevel, DataSourceType
from core.models import DataDomain, Organization
from core.utils import (
    _get_datasource_form_context,
    can_edit_datasource,
    get_allowed_datasource_statuses,
    sync_datasource_domains,
    sync_datasource_organizations,
    resolve_attachment,
    download_attachment_response,
    get_panel_attachments,
    create_attachment_with_initial_version,
    update_attachment_and_active_version,
    create_new_attachment_version,
    soft_delete_attachment_family,
)
from core.utils.datasource_relation_utils import assign_initial_owner
from django.db.models import Count, Prefetch, Q
from django.core.paginator import Paginator
from django.utils import timezone
from core.models import DataSourceResponsibilityAssignment, DataSourcePermissionGrant, DataSourcePermissionEvent, DataSourceAttachment, RLProbeNode
from core.forms import DataSourceResponsibilityAssignmentSiteForm, DataSourceResponsibilityAssignmentEditPanelForm, DataSourcePermissionGrantPanelForm, DataSourcePermissionGrantEditPanelForm, DataSourceAttachmentPanelForm, DataSourceAttachmentFilePanelForm, DataSourceAttachmentUrlPanelForm
from core.utils.panel_permissions import can_access_panel


def datasource_create_view(request):
    if not request.user.is_authenticated:
        return render(request, "portal/acceso_denegado.html")

    if request.method == "POST":
        req_org_codes = request.POST.getlist("organizations")
        req_domain_codes = request.POST.getlist("data_domains")

        name = request.POST.get("name", "").strip()
        description = request.POST.get("description", "").strip()
        content = request.POST.get("content", "").strip()
        status = request.POST.get("status", "").strip()
        data_source_type_id = request.POST.get("data_source_type", "").strip()
        visibility_level_code = request.POST.get("visibility_level", "").strip()
        probe_node_id = request.POST.get("probe_node", "").strip()
        probe_target = request.POST.get("probe_target", "").strip()
        metadata_str = request.POST.get("metadata", "").strip()
        
        metadata = None
        if metadata_str:
            import json
            try:
                metadata = json.loads(metadata_str)
            except json.JSONDecodeError:
                errors = ["Metadata debe ser un JSON válido."]
            else:
                errors = []
        else:
            errors = []

        if not name:
            errors.append("El nombre es obligatorio.")

        allowed_status = get_allowed_datasource_statuses(request.user)

        if status not in allowed_status:
            errors.append("El estado seleccionado no es válido.")

        ds_type = DataSourceType.objects.filter(id=data_source_type_id).first() if data_source_type_id else None
        if not ds_type:
            errors.append("Debe seleccionar un tipo de DataSource válido.")

        visibility_level = VisibilityLevel.objects.filter(code=visibility_level_code).first() if visibility_level_code else None
        if not visibility_level:
            errors.append("Debe seleccionar un nivel de activo válido.")

        organizations_selected = list(Organization.objects.filter(code__in=req_org_codes))
        domains_selected = list(DataDomain.objects.filter(code__in=req_domain_codes))

        if len(req_org_codes) != len(organizations_selected):
            errors.append("Una o más organizaciones no son válidas.")

        if len(req_domain_codes) != len(domains_selected):
            errors.append("Uno o más dominios no son válidos.")

        if not description and not content:
            errors.append("Debes ingresar al menos una descripción o contenido.")

        if errors:
            for error in errors:
                messages.error(request, error)

            datasource = DataSource(
                name=name,
                description=description or None,
                content=content or None,
                status=status or DataSource.Status.PUBLISHED,
                data_source_type=ds_type,
                visibility_level=visibility_level,
                created_by=request.user,
            )

            context = _get_datasource_form_context(
                request,
                datasource=datasource,
                selected_orgs=req_org_codes,
                selected_domains=req_domain_codes,
            )
            context["form_mode"] = "create"
            return render(request, "panel/catalog/datasource_form.html", context)

        try:
            from core.services.datasource import CreateDataSourceService
            
            base_data = {
                "name": name,
                "description": description or None,
                "content": content or None,
                "data_source_type": ds_type,
                "status": status,
                "visibility_level": visibility_level,
                "metadata": metadata,
            }

            probe_node = RLProbeNode.objects.filter(id=probe_node_id).first() if probe_node_id else None

            datasource = CreateDataSourceService.execute(
                creator=request.user,
                base_data=base_data,
                organizations=organizations_selected,
                domains=domains_selected,
                probe_node=probe_node,
                probe_target=probe_target
            )

            messages.success(request, "DataSource creado correctamente.")
            return redirect("panel_datasource_detail", code=datasource.code)

        except Exception as e:
            messages.error(request, f"Ocurrió un error al crear el DataSource: {e}")

            datasource = DataSource(
                name=name,
                description=description or None,
                content=content or None,
                status=status or DataSource.Status.PUBLISHED,
                data_source_type=ds_type,
                visibility_level=visibility_level,
                created_by=request.user,
            )

            context = _get_datasource_form_context(
                request,
                datasource=datasource,
                selected_orgs=req_org_codes,
                selected_domains=req_domain_codes,
            )
            context["form_mode"] = "create"
            return render(request, "panel/catalog/datasource_form.html", context)

    probe_node_id = request.GET.get("probe_node", "")
    probe_target = request.GET.get("probe_target", "")
    node_type = request.GET.get("node_type", "")
    connector = request.GET.get("connector", "")
    initial_name = request.GET.get("name", "")

    datasource = None
    if initial_name or node_type:
        type_code = None
        if connector and node_type:
            type_map = {
                "target": connector,
                "database": f"{connector}_database",
                "schema": f"{connector}_schema",
                "table": f"{connector}_table",
                "view": f"{connector}_view",
            }
            type_code = type_map.get(node_type.toLowerCase() if hasattr(node_type, 'toLowerCase') else node_type.lower())
        elif node_type:
            # Fallback a un tipo genérico si no hay conector
            if node_type.lower() == 'table': type_code = 'DB'
            
        ds_type = DataSourceType.objects.filter(code=type_code).first() if type_code else None
        
        datasource = DataSource(
            name=initial_name,
            data_source_type=ds_type
        )

    context = _get_datasource_form_context(request, datasource=datasource)
    context["form_mode"] = "create"
    
    if probe_node_id and probe_target:
        probe_node = RLProbeNode.objects.filter(id=probe_node_id).first()
        if probe_node:
            context["probe_node"] = probe_node
            context["probe_target"] = probe_target
            
    return render(request, "panel/catalog/datasource_form.html", context)


def datasource_edit_view(request, code):
    datasource = get_object_or_404(
        DataSource.objects.select_related("data_source_type", "visibility_level", "created_by"),
        code=code
    )

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    if request.method == "POST":
        req_org_codes = request.POST.getlist("organizations")
        req_domain_codes = request.POST.getlist("data_domains")

        name = request.POST.get("name", "").strip()
        description = request.POST.get("description", "").strip()
        content = request.POST.get("content", "").strip()
        status = request.POST.get("status", "").strip()
        data_source_type_id = request.POST.get("data_source_type", "").strip()
        visibility_level_code = request.POST.get("visibility_level", "").strip()

        errors = []

        if not name:
            errors.append("El nombre es obligatorio.")

        allowed_status = get_allowed_datasource_statuses(request.user)

        if status not in allowed_status:
            errors.append("El estado seleccionado no es válido.")

        ds_type = DataSourceType.objects.filter(id=data_source_type_id).first() if data_source_type_id else None
        if not ds_type:
            errors.append("Debe seleccionar un tipo de DataSource válido.")

        visibility_level = VisibilityLevel.objects.filter(code=visibility_level_code).first() if visibility_level_code else None
        if not visibility_level:
            errors.append("Debe seleccionar un nivel de activo válido.")

        organizations_selected = list(Organization.objects.filter(code__in=req_org_codes))
        domains_selected = list(DataDomain.objects.filter(code__in=req_domain_codes))

        if len(req_org_codes) != len(organizations_selected):
            errors.append("Una o más organizaciones no son válidas.")

        if len(req_domain_codes) != len(domains_selected):
            errors.append("Uno o más dominios no son válidos.")

        if not description and not content:
            errors.append("Debes ingresar al menos una descripción o contenido.")

        if errors:
            for error in errors:
                messages.error(request, error)

            datasource.name = name
            datasource.description = description or None
            datasource.content = content or None
            datasource.status = status or datasource.status
            datasource.data_source_type = ds_type
            datasource.visibility_level = visibility_level

            context = _get_datasource_form_context(
                request,
                datasource=datasource,
                selected_orgs=req_org_codes,
                selected_domains=req_domain_codes,
            )
            context["form_mode"] = "edit"
            return render(request, "panel/catalog/datasource_form.html", context)

        try:
            from core.services.datasource import UpdateDataSourceService

            base_data = {
                "name": name,
                "description": description or None,
                "content": content or None,
                "status": status,
                "data_source_type": ds_type,
                "visibility_level": visibility_level,
            }

            datasource = UpdateDataSourceService.execute(
                datasource=datasource,
                base_data=base_data,
                organizations=organizations_selected,
                data_domains=domains_selected
            )

            messages.success(request, "DataSource actualizado correctamente.")
            return redirect("panel_datasource_detail", code=datasource.code)

        except Exception as e:
            messages.error(request, f"Ocurrió un error al actualizar el DataSource: {e}")

            context = _get_datasource_form_context(
                request,
                datasource=datasource,
                selected_orgs=req_org_codes,
                selected_domains=req_domain_codes,
            )
            context["form_mode"] = "edit"
            return render(request, "panel/catalog/datasource_form.html", context)

    context = _get_datasource_form_context(request, datasource=datasource)
    context["form_mode"] = "edit"
    return render(request, "panel/catalog/datasource_form.html", context)


def datasource_relations_view(request, code):
    datasource = get_object_or_404(DataSource, code=code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    relations_out = datasource.relations_from.select_related(
        "to_datasource", "to_structure", "from_structure"
    ).order_by("-created_at")

    relations_in = datasource.relations_to.select_related(
        "from_datasource", "from_structure", "to_structure"
    ).order_by("-created_at")

    context = {
        "datasource": datasource,
        "form_mode": "edit",
        "tab": "relations",
        "relations_out": relations_out,
        "relations_in": relations_in,
    }

    return render(request, "panel/catalog/datasource_relations.html", context)


def panel_datasource_list_view(request):
    if not can_access_panel(request.user):
        return redirect('inicio')

    page_number = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))
    search = request.GET.get("search", "").strip()

    qs = DataSource.objects.select_related("data_source_type", "created_by").order_by("-created_at")

    if search:
        qs = qs.filter(
            Q(name__icontains=search) |
            Q(code__icontains=search) |
            Q(description__icontains=search)
        )

    paginator = Paginator(qs, page_size)
    page_obj = paginator.get_page(page_number)

    context = {
        "datasources": page_obj,
        "search": search,
        "filter_search": True,
        "filter_page_size": True,
    }
    return render(request, 'panel/catalog/datasource_list.html', context)


def panel_datasource_detail_view(request, code):
    if not can_access_panel(request.user):
        return redirect('inicio')

    ds = get_object_or_404(DataSource.objects.select_related("data_source_type", "created_by", "visibility_level"), code=code)

    context = {
        "ds": ds,
    }
    return render(request, 'panel/catalog/panel_datasource_detail.html', context)


def panel_datasource_governance_view(request, code):
    datasource = get_object_or_404(DataSource, code=code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    if request.method == "POST":
        action = request.POST.get("action")
        
        if action == "revoke":
            assignment_id = request.POST.get("assignment_id")
            if assignment_id:
                try:
                    assignment = DataSourceResponsibilityAssignment.objects.get(id=assignment_id, datasource=datasource)
                    if assignment.is_active():
                        assignment.revoked_by = request.user
                        assignment.revoked_at = timezone.now()
                        reason = request.POST.get("reason", "").strip()
                        if not reason:
                            reason = "Revocación manual desde panel administrativo."
                        assignment.reason = reason
                        assignment.save()
                        messages.success(request, "Responsabilidad revocada exitosamente.")
                    else:
                        messages.warning(request, "La asignación no está activa.")
                except DataSourceResponsibilityAssignment.DoesNotExist:
                    messages.error(request, "La asignación especificada no existe.")
            return redirect("panel_datasource_governance", code=datasource.code)
            
        else:
            # Handle assignment creation
            form = DataSourceResponsibilityAssignmentSiteForm(request.POST)
            if form.is_valid():
                assignment = form.save(commit=False)
                assignment.datasource = datasource
                assignment.assigned_by = request.user
                assignment.assigned_at = timezone.now()
                assignment.save()
                messages.success(request, "Responsabilidad asignada exitosamente.")
                return redirect("panel_datasource_governance", code=datasource.code)
    else:
        form = DataSourceResponsibilityAssignmentSiteForm()

    now = timezone.now()
    active_assignments = datasource.responsibility_assignments.filter(
        revoked_at__isnull=True,
        valid_from__lte=now
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=now)
    ).select_related("user", "role").order_by("role__name", "user__username")

    inactive_assignments = datasource.responsibility_assignments.filter(
        Q(revoked_at__isnull=False) | Q(valid_until__lt=now)
    ).select_related("user", "role", "assigned_by", "revoked_by").order_by("-assigned_at")

    context = {
        "datasource": datasource,
        "form_mode": "edit",
        "tab": "governance",
        "assignments": active_assignments,
        "inactive_assignments": inactive_assignments,
        "form": form,
    }

    return render(request, "panel/catalog/datasource_governance.html", context)


def panel_datasource_permissions_view(request, code):
    datasource = get_object_or_404(DataSource, code=code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    if request.method == "POST":
        action = request.POST.get("action")
        
        if action == "grant":
            form = DataSourcePermissionGrantPanelForm(request.POST)
            if form.is_valid():
                grant = form.save(commit=False)
                grant.datasource = datasource
                grant.status = DataSourcePermissionGrant.Status.ACTIVE
                grant.granted_by = request.user
                grant.granted_at = timezone.now()
                grant.save()
                
                # Crear evento de auditoría obligatorio
                DataSourcePermissionEvent.objects.create(
                    grant=grant,
                    event_type=DataSourcePermissionEvent.EventType.GRANT,
                    actor=request.user,
                    timestamp=timezone.now(),
                    reason="Permiso concedido desde panel administrativo."
                )
                
                messages.success(request, "Permiso concedido exitosamente.")
                return redirect("panel_datasource_permissions", code=datasource.code)
            else:
                messages.error(request, "Error al conceder el permiso. Por favor, revise el formulario.")
        elif action == "revoke":
            grant_id = request.POST.get("grant_id")
            if grant_id:
                try:
                    grant = DataSourcePermissionGrant.objects.get(id=grant_id, datasource=datasource)
                    if grant.status == DataSourcePermissionGrant.Status.ACTIVE:
                        grant.status = DataSourcePermissionGrant.Status.REVOKED
                        grant.revoked_by = request.user
                        grant.revoked_at = timezone.now()
                        grant.reason = request.POST.get("reason", "Revocación administrativa desde panel.")
                        grant.save()
                        
                        # Crear evento de auditoría obligatorio
                        DataSourcePermissionEvent.objects.create(
                            grant=grant,
                            event_type=DataSourcePermissionEvent.EventType.REVOKE,
                            actor=request.user,
                            timestamp=timezone.now(),
                            reason=grant.reason
                        )
                        
                        messages.success(request, "Permiso revocado lógicamente.")
                    else:
                        messages.warning(request, "El permiso no está activo.")
                except DataSourcePermissionGrant.DoesNotExist:
                    messages.error(request, "El permiso especificado no existe.")
            return redirect("panel_datasource_permissions", code=datasource.code)

    else:
        form = DataSourcePermissionGrantPanelForm()

    now = timezone.now()
    # List all active or future grants, excluding revoked/deleted
    active_grants = datasource.permission_grants.filter(
        status="ACTIVE",
        valid_from__lte=now
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gt=now)
    ).select_related("subject_user", "subject_group", "evidence_attachment", "granted_by").order_by("-granted_at")

    inactive_grants = datasource.permission_grants.exclude(
        id__in=active_grants.values("id")
    ).select_related(
        "subject_user", "subject_group", "evidence_attachment", "granted_by", "revoked_by", "changed_by"
    ).prefetch_related(
        Prefetch("events", queryset=DataSourcePermissionEvent.objects.select_related("actor").order_by("-timestamp"))
    ).order_by("-granted_at")

    context = {
        "datasource": datasource,
        "form_mode": "edit",
        "tab": "permissions",
        "grants": active_grants,
        "inactive_grants": inactive_grants,
        "form": form,
    }

    return render(request, "panel/catalog/datasource_permissions.html", context)

def panel_datasource_governance_edit_view(request, code, assignment_id):
    datasource = get_object_or_404(DataSource, code=code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    assignment = get_object_or_404(DataSourceResponsibilityAssignment, id=assignment_id, datasource=datasource)

    # Validar que sea activa
    if not assignment.is_active() or assignment.revoked_at is not None:
        messages.error(request, "No se puede editar una asignacin revocada o expirada.")
        return redirect("panel_datasource_governance", code=datasource.code)

    if request.method == "POST":
        form = DataSourceResponsibilityAssignmentEditPanelForm(request.POST, request.FILES, instance=assignment)
        if form.is_valid():
            # user and role are disabled in form, so they won't be overridden by POST data, preserving history.
            form.save()
            messages.success(request, "Asignacin actualizada exitosamente.")
            return redirect("panel_datasource_governance", code=datasource.code)
    else:
        form = DataSourceResponsibilityAssignmentEditPanelForm(instance=assignment)

    context = {
        "datasource": datasource,
        "assignment": assignment,
        "form": form,
        "tab": "governance",
    }
    return render(request, "panel/catalog/datasource_governance_edit.html", context)

def panel_datasource_permission_edit_view(request, code, grant_id):
    datasource = get_object_or_404(DataSource, code=code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    grant = get_object_or_404(DataSourcePermissionGrant, id=grant_id, datasource=datasource)

    # Validar que sea activa
    if grant.status != DataSourcePermissionGrant.Status.ACTIVE:
        messages.error(request, "No se puede editar un permiso inactivo, revocado o expirado.")
        return redirect("panel_datasource_permissions", code=datasource.code)

    if request.method == "POST":
        form = DataSourcePermissionGrantEditPanelForm(request.POST, request.FILES, instance=grant)
        if form.is_valid():
            with transaction.atomic():
                grant = form.save(commit=False)
                grant.changed_by = request.user
                grant.save()

                # Crear el evento de auditoría obligatorio
                DataSourcePermissionEvent.objects.create(
                    grant=grant,
                    event_type=DataSourcePermissionEvent.EventType.CHANGE,
                    actor=request.user,
                    timestamp=timezone.now(),
                    reason=form.cleaned_data.get('reason', 'Edición de vigencia o observaciones desde panel.'),
                )

            messages.success(request, "Permiso actualizado exitosamente.")
            return redirect("panel_datasource_permissions", code=datasource.code)
    else:
        form = DataSourcePermissionGrantEditPanelForm(instance=grant)

    context = {
        "datasource": datasource,
        "grant": grant,
        "form": form,
        "tab": "permissions",
    }
    return render(request, "panel/catalog/datasource_permissions_edit.html", context)


def panel_datasource_attachments_view(request, datasource_code):
    datasource = get_object_or_404(DataSource, code=datasource_code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    attachments = get_panel_attachments(
        DataSourceAttachment,
        "datasource",
        datasource,
    )

    context = {
        "datasource": datasource,
        "attachments": attachments,
        "tab": "attachments",
        "form_mode": "edit",
    }
    return render(request, "panel/catalog/datasource_attachments.html", context)


def panel_datasource_attachment_create_view(request, datasource_code):
    datasource = get_object_or_404(DataSource, code=datasource_code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    has_errors = False
    attempted_type = None

    if request.method == "POST":
        attachment_mode = request.POST.get("attachment_mode") or (
            "url" if request.POST.get("external_url") and not request.FILES.get("file") else "file"
        )
        attempted_type = attachment_mode
        attachment = DataSourceAttachment(datasource=datasource, created_by=request.user)

        if attachment_mode == "url":
            form = DataSourceAttachmentUrlPanelForm(request.POST, request.FILES, instance=attachment)
        else:
            form = DataSourceAttachmentFilePanelForm(request.POST, request.FILES, instance=attachment)

        if form.is_valid():
            new_attachment = form.save(commit=False)
            create_attachment_with_initial_version(
                new_attachment,
                parent_field_name="datasource",
                parent_instance=datasource,
                user=request.user,
                raw_code=form.cleaned_data.get("attachment_code") or "",
                version_label=form.cleaned_data.get("version_label") or "",
                status=form.cleaned_data.get("status"),
                file_obj=form.cleaned_data.get("file"),
                external_url=form.cleaned_data.get("external_url"),
            )
            messages.success(request, "Adjunto agregado exitosamente.")
            return redirect("panel_datasource_attachments", datasource_code=datasource.code)

        has_errors = True
    else:
        form = DataSourceAttachmentPanelForm()

    context = {
        "datasource": datasource,
        "form": form,
        "form_mode": "create",
        "tab": "attachments",
        "has_errors": has_errors,
        "attempted_type": attempted_type,
    }
    return render(request, "panel/catalog/datasource_attachment_form.html", context)


def panel_datasource_attachment_edit_view(request, datasource_code, attachment_id):
    datasource = get_object_or_404(DataSource, code=datasource_code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    attachment = get_object_or_404(DataSourceAttachment, id=attachment_id, datasource=datasource)
    current_version = attachment.display_version

    if current_version is None:
        messages.error(request, "No se puede editar un adjunto eliminado.")
        return redirect("panel_datasource_attachments", datasource_code=datasource.code)

    attempted_type = (
        "url" if (current_version.external_url and not current_version.file) else "file"
    )

    has_errors = False
    if request.method == "POST":
        if attempted_type == "url":
            form = DataSourceAttachmentUrlPanelForm(request.POST, request.FILES, instance=attachment)
        else:
            form = DataSourceAttachmentFilePanelForm(request.POST, request.FILES, instance=attachment)

        if form.is_valid():
            updated_attachment = form.save(commit=False)
            update_attachment_and_active_version(
                updated_attachment,
                parent_field_name="datasource",
                parent_instance=datasource,
                raw_code=form.cleaned_data.get("attachment_code"),
                version_label=form.cleaned_data.get("version_label", ""),
                status=form.cleaned_data.get("status"),
                file_obj=form.cleaned_data.get("file"),
                external_url=form.cleaned_data.get("external_url"),
                user=request.user,
            )
            messages.success(request, "Adjunto actualizado exitosamente.")
            return redirect("panel_datasource_attachments", datasource_code=datasource.code)

        has_errors = True
    else:
        if attempted_type == "url":
            form = DataSourceAttachmentUrlPanelForm(instance=attachment)
        else:
            form = DataSourceAttachmentFilePanelForm(instance=attachment)

    context = {
        "datasource": datasource,
        "attachment": attachment,
        "form": form,
        "form_mode": "edit",
        "tab": "attachments",
        "has_errors": has_errors,
        "attempted_type": attempted_type,
    }
    return render(request, "panel/catalog/datasource_attachment_form.html", context)


def panel_datasource_attachment_delete_view(request, datasource_code, attachment_id):
    datasource = get_object_or_404(DataSource, code=datasource_code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    attachment = get_object_or_404(DataSourceAttachment, id=attachment_id, datasource=datasource)

    if request.method == "POST":
        soft_delete_attachment_family(attachment)
        messages.success(request, "Adjunto eliminado lógicamente.")
        return redirect("panel_datasource_attachments", datasource_code=datasource.code)

    return redirect("panel_datasource_attachments", datasource_code=datasource.code)


def panel_datasource_attachment_download_canonical(request, datasource_code, attachment_code, version_ref):
    datasource = get_object_or_404(DataSource, code=datasource_code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    version = resolve_attachment(
        datasource.attachments,
        attachment_code,
        version_ref,
    )

    if not version:
        raise Http404("El adjunto no existe o ha sido eliminado.")

    return download_attachment_response(version)


def panel_datasource_attachment_download_friendly(request, datasource_code, attachment_code, version_ref, attachment_name):
    datasource = get_object_or_404(DataSource, code=datasource_code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    version = resolve_attachment(
        datasource.attachments,
        attachment_code,
        version_ref,
    )

    if not version:
        raise Http404("El adjunto no existe o ha sido eliminado.")

    from django.utils.text import slugify
    expected_slug = slugify(version.attachment.title or version.original_name or "adjunto")
    ext = version.original_name.rsplit('.', 1)[-1] if version.original_name and '.' in version.original_name else ""
    expected_name = f"{expected_slug}.{ext}" if ext else expected_slug

    if attachment_name != expected_name:
        return redirect(
            'panel_datasource_attachment_friendly',
            datasource_code=datasource_code,
            attachment_code=attachment_code,
            version_ref=version_ref,
            attachment_name=expected_name,
        )

    return download_attachment_response(version)


def panel_datasource_attachment_download_legacy(request, datasource_code, attachment_id):
    datasource = get_object_or_404(DataSource, code=datasource_code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    attachment = get_object_or_404(DataSourceAttachment, id=attachment_id, datasource=datasource)
    target_version = attachment.display_version

    if target_version is None:
        raise Http404("El adjunto no existe o ha sido eliminado.")

    return redirect(
        'panel_datasource_attachment_canonical',
        datasource_code=datasource.code,
        attachment_code=attachment.code,
        version_ref=target_version.version_number,
    )


def panel_datasource_attachment_versions_view(request, datasource_code, attachment_code):
    datasource = get_object_or_404(DataSource, code=datasource_code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    family = datasource.attachments.filter(code=attachment_code).first()
    if family:
        versions = (
            family.versions.exclude(status=DataSourceAttachment.Status.DELETED)
            .select_related("created_by", "attachment")
            .order_by("-version_number")
        )
    else:
        versions = []

    context = {
        "datasource": datasource,
        "attachment": family,
        "attachment_code": attachment_code,
        "versions": versions,
        "tab": "attachments",
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.headers.get('hx-request') == 'true':
        return render(request, "panel/catalog/includes/datasource_attachment_versions_table.html", context)

    return render(request, "panel/catalog/datasource_attachment_versions.html", context)


def panel_datasource_attachment_new_version_view(request, datasource_code, attachment_code):
    datasource = get_object_or_404(DataSource, code=datasource_code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    family = datasource.attachments.filter(code=attachment_code).first()
    latest_version = family.display_version if family else None

    if not family or not latest_version:
        messages.error(request, "No se encontró el adjunto original.")
        return redirect("panel_datasource_attachments", datasource_code=datasource.code)

    has_errors = False
    attempted_type = "url" if latest_version.external_url and not latest_version.file else "file"

    if request.method == "POST":
        attachment_mode = request.POST.get("attachment_mode") or attempted_type
        attempted_type = attachment_mode

        if attachment_mode == "url":
            form = DataSourceAttachmentUrlPanelForm(request.POST, request.FILES)
        else:
            form = DataSourceAttachmentFilePanelForm(request.POST, request.FILES)

        if 'attachment_code' in form.fields:
            form.fields['attachment_code'].disabled = True
            form.initial['attachment_code'] = family.code

        if form.is_valid():
            new_version = create_new_attachment_version(
                family,
                user=request.user,
                version_label=form.cleaned_data.get("version_label") or "",
                status=form.cleaned_data.get("status"),
                file_obj=form.cleaned_data.get("file"),
                external_url=form.cleaned_data.get("external_url"),
                title=form.cleaned_data.get("title"),
                description=form.cleaned_data.get("description"),
                purpose=form.cleaned_data.get("purpose"),
                mark_obsolete=bool(request.POST.get("mark_obsolete")),
            )
            messages.success(request, f"Nueva versión {new_version.version_number} creada exitosamente.")
            return redirect(
                "panel_datasource_attachment_versions",
                datasource_code=datasource.code,
                attachment_code=family.code,
            )

        has_errors = True
    else:
        initial_data = {
            "title": family.title,
            "description": family.description,
            "purpose": family.purpose,
            "status": DataSourceAttachment.Status.ACTIVE,
            "attachment_code": family.code,
            "version_label": "",
        }
        if attempted_type == "url":
            form = DataSourceAttachmentUrlPanelForm(initial=initial_data)
        else:
            form = DataSourceAttachmentFilePanelForm(initial=initial_data)

        if 'attachment_code' in form.fields:
            form.fields['attachment_code'].disabled = True

    context = {
        "datasource": datasource,
        "attachment": family,
        "form": form,
        "form_mode": "new_version",
        "tab": "attachments",
        "has_errors": has_errors,
        "attempted_type": attempted_type,
        "latest_version": latest_version,
    }
    return render(request, "panel/catalog/datasource_attachment_form.html", context)


# =============================================================================
# Clasificaciones
# =============================================================================

from core.models import DataSourceClassification
from core.forms import DataSourceClassificationPanelForm
from django.core.exceptions import ValidationError

def panel_datasource_classifications_view(request, code):
    datasource = get_object_or_404(DataSource, code=code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    classifications = datasource.classification_assignments.select_related(
        "option__classification", "created_by"
    ).order_by("option__classification__name", "option__name")

    form = DataSourceClassificationPanelForm()

    context = {
        "datasource": datasource,
        "classifications": classifications,
        "form": form,
        "tab": "classifications",
        "form_mode": "edit",
    }
    return render(request, "panel/catalog/datasource_classifications.html", context)


def panel_datasource_classification_add_view(request, code):
    datasource = get_object_or_404(DataSource, code=code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    if request.method == "POST":
        form = DataSourceClassificationPanelForm(request.POST)
        if form.is_valid():
            classification_assignment = form.save(commit=False)
            classification_assignment.datasource = datasource
            classification_assignment.created_by = request.user
            
            try:
                classification_assignment.full_clean()
                classification_assignment.save()
                messages.success(request, "Clasificación asignada exitosamente.")
            except ValidationError as e:
                # Extraemos el mensaje de error para mostrarlo al usuario
                for field, error_list in e.message_dict.items():
                    for error_msg in error_list:
                        messages.error(request, error_msg)
            except Exception as e:
                messages.error(request, f"Error al asignar la clasificación: {e}")
        else:
            messages.error(request, "Error al procesar el formulario.")

    return redirect("panel_datasource_classifications", code=datasource.code)


def panel_datasource_classification_delete_view(request, code, assignment_id):
    datasource = get_object_or_404(DataSource, code=code)

    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    if request.method == "POST":
        assignment = get_object_or_404(DataSourceClassification, id=assignment_id, datasource=datasource)
        assignment.delete()
        messages.success(request, "Clasificación desvinculada exitosamente.")

    return redirect("panel_datasource_classifications", code=datasource.code)

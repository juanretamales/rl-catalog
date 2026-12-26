from django.contrib import messages
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify

from core.forms import (
    ArtifactAttachmentFilePanelForm,
    ArtifactAttachmentPanelForm,
    ArtifactAttachmentUrlPanelForm,
)
from core.models import Artifact, ArtifactAttachment
from core.utils import (
    create_attachment_with_initial_version,
    create_new_attachment_version,
    download_attachment_response,
    get_panel_attachments,
    resolve_attachment,
    soft_delete_attachment_family,
    update_attachment_and_active_version,
)
from core.utils.panel_permissions import can_access_panel


def panel_artifact_attachments_view(request, artifact_id):
    artifact = get_object_or_404(Artifact, id=artifact_id)

    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html")

    attachments = get_panel_attachments(
        ArtifactAttachment,
        "artifact",
        artifact,
    )

    context = {
        "artifact": artifact,
        "attachments": attachments,
        "tab": "attachments",
        "form_mode": "edit",
    }
    return render(request, "panel/catalog/artifact_attachments.html", context)


def panel_artifact_attachment_create_view(request, artifact_id):
    artifact = get_object_or_404(Artifact, id=artifact_id)

    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html")

    has_errors = False
    attempted_type = None

    if request.method == "POST":
        attachment_mode = request.POST.get("attachment_mode") or (
            "url" if request.POST.get("external_url") and not request.FILES.get("file") else "file"
        )
        attempted_type = attachment_mode
        attachment = ArtifactAttachment(artifact=artifact, created_by=request.user)

        if attachment_mode == "url":
            form = ArtifactAttachmentUrlPanelForm(request.POST, request.FILES, instance=attachment)
        else:
            form = ArtifactAttachmentFilePanelForm(request.POST, request.FILES, instance=attachment)

        if form.is_valid():
            new_attachment = form.save(commit=False)
            create_attachment_with_initial_version(
                new_attachment,
                parent_field_name="artifact",
                parent_instance=artifact,
                user=request.user,
                raw_code=form.cleaned_data.get("attachment_code") or "",
                version_label=form.cleaned_data.get("version_label") or "",
                status=form.cleaned_data.get("status"),
                file_obj=form.cleaned_data.get("file"),
                external_url=form.cleaned_data.get("external_url"),
            )
            messages.success(request, "Adjunto agregado exitosamente.")
            return redirect("panel_artifact_attachments", artifact_id=artifact.id)

        has_errors = True
    else:
        form = ArtifactAttachmentPanelForm()

    context = {
        "artifact": artifact,
        "form": form,
        "form_mode": "create",
        "tab": "attachments",
        "has_errors": has_errors,
        "attempted_type": attempted_type,
    }
    return render(request, "panel/catalog/artifact_attachment_form.html", context)


def panel_artifact_attachment_edit_view(request, artifact_id, attachment_id):
    artifact = get_object_or_404(Artifact, id=artifact_id)

    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html")

    attachment = get_object_or_404(ArtifactAttachment, id=attachment_id, artifact=artifact)
    current_version = attachment.display_version

    if current_version is None:
        messages.error(request, "No se puede editar un adjunto eliminado.")
        return redirect("panel_artifact_attachments", artifact_id=artifact.id)

    has_errors = False
    attempted_type = (
        "url" if (current_version.external_url and not current_version.file) else "file"
    )

    if request.method == "POST":
        if attempted_type == "url":
            form = ArtifactAttachmentUrlPanelForm(request.POST, request.FILES, instance=attachment)
        else:
            form = ArtifactAttachmentFilePanelForm(request.POST, request.FILES, instance=attachment)

        if form.is_valid():
            updated_attachment = form.save(commit=False)
            update_attachment_and_active_version(
                updated_attachment,
                parent_field_name="artifact",
                parent_instance=artifact,
                raw_code=form.cleaned_data.get("attachment_code"),
                version_label=form.cleaned_data.get("version_label", ""),
                status=form.cleaned_data.get("status"),
                file_obj=form.cleaned_data.get("file"),
                external_url=form.cleaned_data.get("external_url"),
                user=request.user,
            )
            messages.success(request, "Adjunto actualizado exitosamente.")
            return redirect("panel_artifact_attachments", artifact_id=artifact.id)

        has_errors = True
    else:
        if attempted_type == "url":
            form = ArtifactAttachmentUrlPanelForm(instance=attachment)
        else:
            form = ArtifactAttachmentFilePanelForm(instance=attachment)

    context = {
        "artifact": artifact,
        "attachment": attachment,
        "form": form,
        "form_mode": "edit",
        "tab": "attachments",
        "has_errors": has_errors,
        "attempted_type": attempted_type,
    }
    return render(request, "panel/catalog/artifact_attachment_form.html", context)


def panel_artifact_attachment_delete_view(request, artifact_id, attachment_id):
    artifact = get_object_or_404(Artifact, id=artifact_id)

    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html")

    attachment = get_object_or_404(ArtifactAttachment, id=attachment_id, artifact=artifact)

    if request.method == "POST":
        soft_delete_attachment_family(attachment)
        messages.success(request, "Adjunto eliminado lógicamente.")
        return redirect("panel_artifact_attachments", artifact_id=artifact.id)

    return redirect("panel_artifact_attachments", artifact_id=artifact.id)


def panel_artifact_attachment_download_canonical(request, artifact_id, attachment_code, version_ref):
    artifact = get_object_or_404(Artifact, id=artifact_id)

    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html")

    version = resolve_attachment(
        artifact.attachments,
        attachment_code,
        version_ref,
    )

    if not version:
        raise Http404("El adjunto no existe o ha sido eliminado.")

    return download_attachment_response(version)


def panel_artifact_attachment_download_friendly(request, artifact_id, attachment_code, version_ref, attachment_name):
    artifact = get_object_or_404(Artifact, id=artifact_id)

    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html")

    version = resolve_attachment(
        artifact.attachments,
        attachment_code,
        version_ref,
    )

    if not version:
        raise Http404("El adjunto no existe o ha sido eliminado.")

    expected_slug = slugify(version.attachment.title or version.original_name or "adjunto")
    ext = version.original_name.rsplit('.', 1)[-1] if version.original_name and '.' in version.original_name else ""
    expected_name = f"{expected_slug}.{ext}" if ext else expected_slug

    if attachment_name != expected_name:
        return redirect(
            'panel_artifact_attachment_friendly',
            artifact_id=artifact_id,
            attachment_code=attachment_code,
            version_ref=version_ref,
            attachment_name=expected_name,
        )

    return download_attachment_response(version)


def panel_artifact_attachment_download_legacy(request, artifact_id, attachment_id):
    artifact = get_object_or_404(Artifact, id=artifact_id)

    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html")

    attachment = get_object_or_404(ArtifactAttachment, id=attachment_id, artifact=artifact)
    target_version = attachment.display_version

    if target_version is None:
        raise Http404("El adjunto no existe o ha sido eliminado.")

    return redirect(
        'panel_artifact_attachment_canonical',
        artifact_id=artifact.id,
        attachment_code=attachment.code,
        version_ref=target_version.version_number,
    )


def panel_artifact_attachment_versions_view(request, artifact_id, attachment_code):
    artifact = get_object_or_404(Artifact, id=artifact_id)

    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html")

    family = artifact.attachments.filter(code=attachment_code).first()
    if family:
        versions = (
            family.versions.exclude(status=ArtifactAttachment.Status.DELETED)
            .select_related("created_by", "attachment")
            .order_by("-version_number")
        )
    else:
        versions = []

    context = {
        "artifact": artifact,
        "attachment": family,
        "attachment_code": attachment_code,
        "versions": versions,
        "tab": "attachments",
    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.headers.get('hx-request') == 'true':
        return render(request, "panel/catalog/includes/artifact_attachment_versions_table.html", context)

    return render(request, "panel/catalog/artifact_attachment_versions.html", context)


def panel_artifact_attachment_new_version_view(request, artifact_id, attachment_code):
    artifact = get_object_or_404(Artifact, id=artifact_id)

    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html")

    family = artifact.attachments.filter(code=attachment_code).first()
    latest_version = family.display_version if family else None

    if not family or not latest_version:
        messages.error(request, "No se encontró el adjunto original.")
        return redirect("panel_artifact_attachments", artifact_id=artifact.id)

    has_errors = False
    attempted_type = "url" if latest_version.external_url and not latest_version.file else "file"

    if request.method == "POST":
        attachment_mode = request.POST.get("attachment_mode") or attempted_type
        attempted_type = attachment_mode

        if attachment_mode == "url":
            form = ArtifactAttachmentUrlPanelForm(request.POST, request.FILES)
        else:
            form = ArtifactAttachmentFilePanelForm(request.POST, request.FILES)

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
                "panel_artifact_attachment_versions",
                artifact_id=artifact.id,
                attachment_code=family.code,
            )

        has_errors = True
    else:
        initial_data = {
            "title": family.title,
            "description": family.description,
            "purpose": family.purpose,
            "status": ArtifactAttachment.Status.ACTIVE,
            "attachment_code": family.code,
            "version_label": "",
        }
        if attempted_type == "url":
            form = ArtifactAttachmentUrlPanelForm(initial=initial_data)
        else:
            form = ArtifactAttachmentFilePanelForm(initial=initial_data)

        if 'attachment_code' in form.fields:
            form.fields['attachment_code'].disabled = True

    context = {
        "artifact": artifact,
        "attachment": family,
        "form": form,
        "form_mode": "new_version",
        "tab": "attachments",
        "has_errors": has_errors,
        "attempted_type": attempted_type,
        "latest_version": latest_version,
    }
    return render(request, "panel/catalog/artifact_attachment_form.html", context)

from django.shortcuts import get_object_or_404, redirect, render
from django.http import Http404

from core.models import Artifact, ArtifactAttachment
from core.utils import resolve_attachment, download_attachment_response


def site_artifact_attachment_download_canonical(request, pk, attachment_code, version_ref):
    # No custom permission check for Artifact in Site currently, 
    # relying on the existence of the artifact (get_object_or_404)
    artifact = get_object_or_404(Artifact, pk=pk)

    # For Site, we only allow downloading ACTIVE attachments
    version = resolve_attachment(
        artifact.attachments.filter(versions__status=ArtifactAttachment.Status.ACTIVE),
        attachment_code,
        version_ref,
        active_only=True,
    )

    if not version:
        raise Http404("El adjunto no existe, está obsoleto o ha sido eliminado.")

    return download_attachment_response(version)


def site_artifact_attachment_download_friendly(request, pk, attachment_code, version_ref, attachment_name):
    # No custom permission check for Artifact in Site currently
    artifact = get_object_or_404(Artifact, pk=pk)

    # For Site, we only allow downloading ACTIVE attachments
    version = resolve_attachment(
        artifact.attachments.filter(versions__status=ArtifactAttachment.Status.ACTIVE),
        attachment_code,
        version_ref,
        active_only=True,
    )

    if not version:
        raise Http404("El adjunto no existe, está obsoleto o ha sido eliminado.")

    from django.utils.text import slugify
    expected_slug = slugify(version.attachment.title or version.original_name or "adjunto")
    ext = version.original_name.rsplit('.', 1)[-1] if version.original_name and '.' in version.original_name else ""
    expected_name = f"{expected_slug}.{ext}" if ext else expected_slug

    if attachment_name != expected_name:
        return redirect('site_artifact_attachment_friendly', pk=pk, attachment_code=attachment_code, version_ref=version_ref, attachment_name=expected_name)

    return download_attachment_response(version)

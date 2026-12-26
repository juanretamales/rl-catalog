from django.shortcuts import get_object_or_404, redirect, render
from django.http import Http404

from core.models import DataSource, DataSourceAttachment
from core.utils.datasource_visibility import can_view_datasource
from core.utils import resolve_attachment, download_attachment_response


def site_datasource_attachment_download_canonical(request, code, attachment_code, version_ref):
    datasource = get_object_or_404(DataSource, code=code)

    if not can_view_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    # For Site, we only allow downloading ACTIVE attachments
    version = resolve_attachment(
        datasource.attachments.filter(versions__status=DataSourceAttachment.Status.ACTIVE),
        attachment_code,
        version_ref,
        active_only=True,
    )

    if not version:
        raise Http404("El adjunto no existe, está obsoleto o ha sido eliminado.")

    return download_attachment_response(version)


def site_datasource_attachment_download_friendly(request, code, attachment_code, version_ref, attachment_name):
    datasource = get_object_or_404(DataSource, code=code)

    if not can_view_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html")

    # For Site, we only allow downloading ACTIVE attachments
    version = resolve_attachment(
        datasource.attachments.filter(versions__status=DataSourceAttachment.Status.ACTIVE),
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
        return redirect('site_datasource_attachment_friendly', code=code, attachment_code=attachment_code, version_ref=version_ref, attachment_name=expected_name)

    return download_attachment_response(version)

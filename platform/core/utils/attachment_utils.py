from django.db import transaction
from django.db.models import Max, Prefetch
from django.http import FileResponse, Http404
from django.shortcuts import redirect
from django.utils.text import slugify

from core.models.baseAttachment import AbstractAttachmentVersion


NON_DELETED_STATUSES = [
    AbstractAttachmentVersion.Status.DRAFT,
    AbstractAttachmentVersion.Status.ACTIVE,
    AbstractAttachmentVersion.Status.OBSOLETE,
]


def infer_attachment_kind(file_obj=None, external_url=None):
    """Determina el Kind técnico de una versión a partir del archivo o URL."""
    if external_url and not file_obj:
        return AbstractAttachmentVersion.Kind.URL

    if file_obj and getattr(file_obj, "name", None):
        ext = file_obj.name.rsplit(".", 1)[-1].lower() if "." in file_obj.name else ""
        if ext in ["jpg", "jpeg", "png", "gif", "webp", "svg"]:
            return AbstractAttachmentVersion.Kind.IMAGE
        if ext == "csv":
            return AbstractAttachmentVersion.Kind.CSV
        if ext in ["xls", "xlsx"]:
            return AbstractAttachmentVersion.Kind.EXCEL
        if ext == "pdf":
            return AbstractAttachmentVersion.Kind.PDF
        if ext == "md":
            return AbstractAttachmentVersion.Kind.MARKDOWN
    return AbstractAttachmentVersion.Kind.OTHER


def generate_unique_attachment_code(
    model_class,
    parent_field_name,
    parent_instance,
    raw_code="",
    title="",
    exclude_pk=None,
):
    """Genera un código slug único para una familia de adjuntos dentro de su activo padre."""
    base = slugify(raw_code or title or "adjunto")[:90] or "adjunto"
    qs = model_class.objects.filter(**{parent_field_name: parent_instance})
    if exclude_pk is not None:
        qs = qs.exclude(pk=exclude_pk)

    candidate = base
    suffix = 2
    while qs.filter(code=candidate).exists():
        candidate = f"{base[:85]}-{suffix}"
        suffix += 1
    return candidate


def resolve_attachment(queryset, attachment_code, version_ref, active_only=False):
    """
    Resuelve la versión concreta de una familia de adjuntos según `version_ref`
    ('latest', 'active', o número entero de versión).
    Devuelve la instancia de *AttachmentVersion (no la familia).
    """
    family = queryset.filter(code=attachment_code).distinct().first()
    if not family:
        return None

    versions_qs = family.versions.select_related("attachment")
    if active_only:
        versions_qs = versions_qs.filter(status=AbstractAttachmentVersion.Status.ACTIVE)
    else:
        versions_qs = versions_qs.exclude(status=AbstractAttachmentVersion.Status.DELETED)

    if version_ref in ("latest", "active"):
        return (
            versions_qs.filter(status=AbstractAttachmentVersion.Status.ACTIVE)
            .order_by("-version_number")
            .first()
            or versions_qs.order_by("-version_number").first()
        )

    try:
        version_number = int(version_ref)
    except (TypeError, ValueError):
        return None
    return versions_qs.filter(version_number=version_number).first()


def download_attachment_response(version):
    """Devuelve un FileResponse para descargar la versión o redirige a su URL externa."""
    if not version:
        raise Http404("Versión no encontrada.")

    if version.external_url:
        return redirect(version.external_url)

    if not version.file:
        raise Http404("El recurso físico no fue encontrado.")

    try:
        return FileResponse(
            version.file.open(),
            as_attachment=False,
            filename=version.original_name or "file",
        )
    except Exception:
        raise Http404("Error al acceder al archivo.")


def get_latest_active_attachments(model_class, parent_field_name, parent_instance):
    """
    Devuelve las familias de adjuntos que tienen al menos una versión ACTIVE.
    Prefetch de la versión activa como `prefetched_active_versions` para evitar N+1.
    """
    version_model = model_class.versions.rel.related_model

    active_versions_prefetch = Prefetch(
        "versions",
        queryset=version_model.objects.filter(
            status=AbstractAttachmentVersion.Status.ACTIVE
        ).order_by("-version_number"),
        to_attr="prefetched_active_versions",
    )

    qs = (
        model_class.objects.filter(
            **{parent_field_name: parent_instance},
            versions__status=AbstractAttachmentVersion.Status.ACTIVE,
        )
        .select_related("created_by")
        .prefetch_related(active_versions_prefetch)
        .distinct()
        .order_by("-created_at")
    )
    return list(qs)


def get_panel_attachments(model_class, parent_field_name, parent_instance):
    """
    Devuelve las familias de adjuntos visibles en Panel (con al menos una versión no DELETED),
    anotando `version_count` sin consultas N+1.
    """
    version_model = model_class.versions.rel.related_model

    non_deleted_prefetch = Prefetch(
        "versions",
        queryset=version_model.objects.filter(status__in=NON_DELETED_STATUSES)
        .select_related("created_by")
        .order_by("-version_number"),
        to_attr="prefetched_non_deleted_versions",
    )
    active_prefetch = Prefetch(
        "versions",
        queryset=version_model.objects.filter(
            status=AbstractAttachmentVersion.Status.ACTIVE
        ).order_by("-version_number"),
        to_attr="prefetched_active_versions",
    )

    qs = (
        model_class.objects.filter(
            **{parent_field_name: parent_instance},
            versions__status__in=NON_DELETED_STATUSES,
        )
        .select_related("created_by")
        .prefetch_related(non_deleted_prefetch, active_prefetch)
        .distinct()
        .order_by("-created_at")
    )

    families = list(qs)
    for fam in families:
        fam.version_count = len(fam.prefetched_non_deleted_versions)
    return families


@transaction.atomic
def create_attachment_with_initial_version(
    family,
    *,
    parent_field_name,
    parent_instance,
    user,
    raw_code="",
    version_label="",
    status=None,
    file_obj=None,
    external_url=None,
):
    """Crea una familia de adjunto y su versión inicial (v1) de forma atómica."""
    model_class = type(family)
    version_model = model_class.versions.rel.related_model

    setattr(family, parent_field_name, parent_instance)
    family.created_by = user
    family.code = generate_unique_attachment_code(
        model_class,
        parent_field_name,
        parent_instance,
        raw_code=raw_code or family.code,
        title=family.title,
    )
    family.last_assigned_version_number = 1
    family.save()

    resolved_status = status or AbstractAttachmentVersion.Status.ACTIVE
    version = version_model(
        attachment=family,
        version_number=1,
        version_label=(version_label or "").strip(),
        status=resolved_status,
        kind=infer_attachment_kind(file_obj=file_obj, external_url=external_url),
        created_by=user,
    )
    if file_obj:
        version.file = file_obj
        version.original_name = getattr(file_obj, "name", "") or ""
        version.size_bytes = getattr(file_obj, "size", None)
    else:
        version.external_url = external_url

    version.save()
    return family, version


@transaction.atomic
def update_attachment_and_active_version(
    family,
    *,
    parent_field_name,
    parent_instance,
    raw_code=None,
    version_label=None,
    status=None,
    file_obj=None,
    external_url=None,
    user=None,
):
    """Actualiza la metadata de la familia y la versión activa/vigente asociada."""
    model_class = type(family)
    version_model = model_class.versions.rel.related_model

    if raw_code is not None and raw_code.strip():
        new_slug = slugify(raw_code.strip())
        if new_slug and new_slug != family.code:
            family.code = generate_unique_attachment_code(
                model_class,
                parent_field_name,
                parent_instance,
                raw_code=new_slug,
                title=family.title,
                exclude_pk=family.pk,
            )
    elif not family.code:
        family.code = generate_unique_attachment_code(
            model_class,
            parent_field_name,
            parent_instance,
            title=family.title,
            exclude_pk=family.pk,
        )

    family.save()

    target_version = family.display_version
    if target_version is None:
        next_num = (
            max(
                family.last_assigned_version_number,
                family.versions.aggregate(m=Max("version_number"))["m"] or 0,
            )
            + 1
        )
        family.last_assigned_version_number = next_num
        family.save(update_fields=["last_assigned_version_number"])
        target_version = version_model(
            attachment=family,
            version_number=next_num,
            status=status or AbstractAttachmentVersion.Status.ACTIVE,
            created_by=user or family.created_by,
        )

    if version_label is not None:
        target_version.version_label = version_label.strip()
    if status:
        target_version.status = status

    if file_obj:
        target_version.file = file_obj
        target_version.external_url = None
        target_version.original_name = getattr(file_obj, "name", "") or ""
        target_version.size_bytes = getattr(file_obj, "size", None)
        target_version.kind = infer_attachment_kind(file_obj=file_obj)
    elif external_url:
        target_version.external_url = external_url
        target_version.file = None
        target_version.kind = AbstractAttachmentVersion.Kind.URL

    target_version.save()
    return family, target_version


@transaction.atomic
def create_new_attachment_version(
    family,
    *,
    user,
    version_label="",
    status=None,
    file_obj=None,
    external_url=None,
    title=None,
    description=None,
    purpose=None,
    mark_obsolete=False,
):
    """Agrega una nueva versión secuencial a una familia de adjuntos existente."""
    model_class = type(family)
    version_model = model_class.versions.rel.related_model

    if title is not None:
        family.title = title
    if description is not None:
        family.description = description
    if purpose is not None:
        family.purpose = purpose

    max_existing = family.versions.aggregate(m=Max("version_number"))["m"] or 0
    next_num = max(family.last_assigned_version_number, max_existing) + 1
    family.last_assigned_version_number = next_num
    family.save()

    if mark_obsolete:
        family.versions.filter(status=AbstractAttachmentVersion.Status.ACTIVE).update(
            status=AbstractAttachmentVersion.Status.OBSOLETE
        )

    resolved_status = status or AbstractAttachmentVersion.Status.ACTIVE
    version = version_model(
        attachment=family,
        version_number=next_num,
        version_label=(version_label or "").strip(),
        status=resolved_status,
        kind=infer_attachment_kind(file_obj=file_obj, external_url=external_url),
        created_by=user,
    )
    if file_obj:
        version.file = file_obj
        version.original_name = getattr(file_obj, "name", "") or ""
        version.size_bytes = getattr(file_obj, "size", None)
    else:
        version.external_url = external_url

    version.save()
    return version


@transaction.atomic
def soft_delete_attachment_family(family):
    """Marca como DELETED todas las versiones activas/no eliminadas de la familia."""
    return family.versions.exclude(
        status=AbstractAttachmentVersion.Status.DELETED
    ).update(status=AbstractAttachmentVersion.Status.DELETED)

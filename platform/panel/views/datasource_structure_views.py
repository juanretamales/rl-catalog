from urllib.parse import urlencode

from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from core.forms.dataSourceStructureForm import (
    DataSourceFieldEditForm,
    DataSourceStructureEditForm,
)
from core.models import DataSource, DataSourceField, DataSourceStructure
from core.services.datasource import (
    UpdateDataSourceFieldService,
    UpdateDataSourceStructureService,
)
from core.utils import can_edit_datasource


def _redirect_structures_list(datasource_code: str, request):
    base_url = reverse("panel_datasource_structures", kwargs={"code": datasource_code})
    params = {}
    page = (request.POST.get("page") or request.GET.get("page") or "").strip()
    q = (request.POST.get("q") or request.GET.get("q") or "").strip()
    show_archived = (request.POST.get("show_archived") or request.GET.get("show_archived") or "").strip()
    if page:
        params["page"] = page
    if q:
        params["q"] = q
    if show_archived == "1":
        params["show_archived"] = "1"
    if params:
        return redirect(f"{base_url}?{urlencode(params)}")
    return redirect(base_url)


def _is_archived_structure(struct: DataSourceStructure) -> bool:
    return bool(struct.is_dropped_in_source or struct.status == DataSourceStructure.Status.DELETED)


def panel_datasource_structures_view(request, code):
    datasource = get_object_or_404(
        DataSource.objects.select_related("data_source_type"),
        code=code,
    )
    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html", status=403)

    root_structures = list(
        datasource.structures.filter(parent__isnull=True)
        .prefetch_related("fields", "children", "children__fields")
        .order_by("sort_order", "name")
    )

    schema_roots = []
    all_flat_structures = []
    for struct in root_structures:
        children = list(struct.children.all())
        if children:
            schema_roots.append(struct)
            if struct.fields.all():
                all_flat_structures.append(struct)
            all_flat_structures.extend(children)
        else:
            all_flat_structures.append(struct)

    show_archived = request.GET.get("show_archived") == "1"
    archived_count = sum(1 for s in all_flat_structures if _is_archived_structure(s))

    visible_structures = (
        all_flat_structures
        if show_archived
        else [s for s in all_flat_structures if not _is_archived_structure(s)]
    )

    q = (request.GET.get("q") or "").strip()
    if q:
        q_lower = q.lower()
        filtered_structures = [
            s for s in visible_structures
            if q_lower in s.name.lower()
            or (s.display_name and q_lower in s.display_name.lower())
            or (s.parent and q_lower in s.parent.name.lower())
        ]
    else:
        filtered_structures = visible_structures

    paginator = Paginator(filtered_structures, 10)
    page_obj = paginator.get_page(request.GET.get("page") or 1)
    query_params = {}
    if q:
        query_params["q"] = q
    if show_archived:
        query_params["show_archived"] = "1"
    pagination_query = urlencode(query_params)

    return render(
        request,
        "panel/catalog/datasource_structures.html",
        {
            "ds": datasource,
            "root_structures": root_structures,
            "schema_roots": schema_roots,
            "page_obj": page_obj,
            "q": q,
            "show_archived": show_archived,
            "archived_count": archived_count,
            "total_structures_count": len(visible_structures),
            "pagination_query": pagination_query,
        },
    )


def panel_datasource_structure_edit_view(request, code, structure_id):
    datasource = get_object_or_404(DataSource, code=code)
    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html", status=403)

    structure = get_object_or_404(
        DataSourceStructure,
        id=structure_id,
        datasource=datasource,
    )

    if request.method == "POST":
        form = DataSourceStructureEditForm(request.POST, instance=structure)
        if form.is_valid():
            UpdateDataSourceStructureService.execute(
                structure,
                form.cleaned_data,
                user=request.user,
            )
            messages.success(
                request,
                f"Estructura '{structure.name}' actualizada correctamente.",
            )
        else:
            messages.error(
                request,
                "No se pudo actualizar la estructura. Revisa los datos ingresados.",
            )

    return _redirect_structures_list(datasource.code, request)


def panel_datasource_field_edit_view(request, code, field_id):
    datasource = get_object_or_404(DataSource, code=code)
    if not can_edit_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html", status=403)

    field = get_object_or_404(
        DataSourceField.objects.select_related("structure"),
        id=field_id,
        structure__datasource=datasource,
    )

    if request.method == "POST":
        form = DataSourceFieldEditForm(request.POST, instance=field)
        if form.is_valid():
            UpdateDataSourceFieldService.execute(
                field,
                form.cleaned_data,
                user=request.user,
            )
            messages.success(
                request,
                f"Campo '{field.name}' actualizado correctamente.",
            )
        else:
            messages.error(
                request,
                "No se pudo actualizar el campo. Revisa los datos ingresados.",
            )

    return _redirect_structures_list(datasource.code, request)

from urllib.parse import urlencode

from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render
import json
from core.utils.lineage import get_local_lineage_graph
from core.utils.datasource_structure_links import resolve_structure_datasources
from core.utils.diagram import build_datasource_diagram

from core.models import DataSource, DataSourceDomain, DataSourceOrganization
from core.utils import can_edit_datasource, render_markdown_safe, get_latest_active_attachments
from core.utils.datasource_visibility import can_view_datasource
from core.models import DataSourceAttachment, DataSourceAccessEvent


def datasource_detail_view(request, code):
    datasource = get_object_or_404(
        DataSource.objects.select_related(
            "data_source_type",
            "visibility_level",
            "created_by",
            "licence",
        ),
        code=code,
    )

    if not can_view_datasource(request.user, datasource):
        return render(request, "portal/acceso_denegado.html", status=404)

    # Auditar acceso
    def get_client_ip(request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR')
        
    DataSourceAccessEvent.objects.create(
        datasource=datasource,
        user=request.user if request.user.is_authenticated else None,
        action=DataSourceAccessEvent.Action.VIEW,
        result=DataSourceAccessEvent.Result.SUCCESS,
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )

    organizations = DataSourceOrganization.objects.filter(
        datasource=datasource
    ).select_related("organization")

    domains = DataSourceDomain.objects.filter(
        datasource=datasource
    ).select_related("domain")

    description_html = render_markdown_safe(datasource.description)
    content_html = render_markdown_safe(datasource.content)

    root_structures = list(
        datasource.structures.filter(
            parent__isnull=True
        ).prefetch_related(
            "fields",
            "children",
            "children__fields"
        ).order_by("sort_order", "name")
    )

    structure_datasource_map = resolve_structure_datasources(
        datasource,
        root_structures,
        request.user,
    )
    for struct in root_structures:
        struct.linked_datasource = structure_datasource_map.get(struct.id)
        for child in struct.children.all():
            child.linked_datasource = structure_datasource_map.get(child.id)

    diagram_data = build_datasource_diagram(
        datasource,
        root_structures,
        structure_ds_map=structure_datasource_map,
    )
    diagram_data_json = json.dumps(diagram_data) if diagram_data else None

    # Aplanar estructuras para paginación (si un schema raíz tiene hijos, se paginan los hijos)
    all_flat_structures = []
    for struct in root_structures:
        children = list(struct.children.all())
        if children:
            if struct.fields.all():
                all_flat_structures.append(struct)
            all_flat_structures.extend(children)
        else:
            all_flat_structures.append(struct)

    # Mapa de tablas del DataSource para navegación interactiva de FKs
    unfiltered_paginator = Paginator(all_flat_structures, 10)
    fk_target_map = {}
    for page_num in unfiltered_paginator.page_range:
        for s in unfiltered_paginator.page(page_num).object_list:
            entry = {"id": s.id, "page": page_num, "name": s.name}
            fk_target_map.setdefault(s.name.lower(), entry)
            if s.parent:
                fk_target_map[f"{s.parent.name.lower()}.{s.name.lower()}"] = entry

    struct_q = (request.GET.get("struct_q") or "").strip()
    struct_page = request.GET.get("struct_page") or ""
    highlight_id = (request.GET.get("highlight") or "").strip()

    if struct_q:
        q_lower = struct_q.lower()
        filtered_structures = [
            s for s in all_flat_structures
            if q_lower in s.name.lower()
            or (s.display_name and q_lower in s.display_name.lower())
            or (s.parent and q_lower in s.parent.name.lower())
        ]
    else:
        filtered_structures = all_flat_structures

    struct_paginator = Paginator(filtered_structures, 10)
    structures_page = struct_paginator.get_page(struct_page or 1)
    current_page_ids = {s.id for s in structures_page.object_list}

    for s in structures_page.object_list:
        schema_prefix = s.parent.name.lower() if s.parent_id and s.parent else ""
        s_fields = list(s.fields.all())
        s.has_custom_display_names = any(
            bool(f.display_name and f.display_name != f.name)
            for f in s_fields
        )
        for field in s_fields:
            field.fk_target = None
            if not field.is_foreign_key:
                continue
            meta = field.metadata or {}
            ref_table = (meta.get("referenced_table") or "").strip()
            ref_col = (meta.get("referenced_column") or "").strip()
            if not ref_table:
                continue
            target = None
            if "." in ref_table:
                target = fk_target_map.get(ref_table.lower()) or fk_target_map.get(
                    ref_table.rsplit(".", 1)[1].lower()
                )
            else:
                if schema_prefix:
                    target = fk_target_map.get(f"{schema_prefix}.{ref_table.lower()}")
                if target is None:
                    target = fk_target_map.get(ref_table.lower())
            if target:
                field.fk_target = {
                    "id": target["id"],
                    "page": target["page"],
                    "table": ref_table,
                    "column": ref_col,
                    "same_page": target["id"] in current_page_ids,
                }
            else:
                field.fk_target = {
                    "id": None,
                    "page": None,
                    "table": ref_table,
                    "column": ref_col,
                    "same_page": False,
                }
        s.display_fields = s_fields

    struct_pagination_query = urlencode({"struct_q": struct_q}) if struct_q else ""
    active_structure_tab = (
        "struct_page" in request.GET
        or "struct_q" in request.GET
        or "highlight" in request.GET
    )

    attachments = get_latest_active_attachments(
        DataSourceAttachment,
        'datasource',
        datasource
    )

    relations_incoming = datasource.relations_to.select_related("from_datasource", "from_datasource__data_source_type")
    relations_outgoing = datasource.relations_from.select_related("to_datasource", "to_datasource__data_source_type")
    artifacts_generated_by = datasource.as_output_in_artifacts.all()
    artifacts_used_by = datasource.as_input_in_artifacts.all()

    context = {
        "datasource": datasource,
        "organizations": organizations,
        "domains": domains,
        "description_html": description_html,
        "content_html": content_html,
        "can_edit_datasource": can_edit_datasource(request.user, datasource),
        "root_structures": root_structures,
        "structures_page": structures_page,
        "total_structures_count": len(all_flat_structures),
        "struct_q": struct_q,
        "struct_pagination_query": struct_pagination_query,
        "highlight_id": highlight_id,
        "active_structure_tab": active_structure_tab,
        "structure_datasource_map": structure_datasource_map,
        "diagram_data_json": diagram_data_json,
        "attachments": attachments,
        "relations_incoming": relations_incoming,
        "relations_outgoing": relations_outgoing,
        "artifacts_generated_by": artifacts_generated_by,
        "artifacts_used_by": artifacts_used_by,
        "lineage_data_json": json.dumps(get_local_lineage_graph(datasource)),
    }

    return render(request, "portal/site/catalog/datasource_detail.html", context)

"""
Vistas administrativas del Centro de Resolución de Conflictos de Esquema (Panel).

Capa: panel.views.schema_conflicts
Propósito: Permitir a administradores y Data Stewards revisar discrepancias detectadas
entre la base de datos origen y el catálogo RL Catalog, y resolverlas mediante una interfaz
3-way merge con trazabilidad de auditoría.
"""

from __future__ import annotations

from urllib.parse import urlencode

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from core.models import DataSourceField, DataSourceStructure, SchemaConflict
from core.services.schema.reconciliation_service import SchemaReconciliationService
from core.utils.panel_permissions import can_access_panel


VALID_STATUS_FILTERS = {
    SchemaConflict.Status.PENDING,
    SchemaConflict.Status.RESOLVED,
    SchemaConflict.Status.IGNORED,
    "ALL",
}


def conflict_list_view(request):
    """Lista paginada y filtrable de conflictos de esquema en el Panel."""
    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html", status=403)

    status_filter = (request.GET.get("status") or SchemaConflict.Status.PENDING).strip().upper()
    if status_filter not in VALID_STATUS_FILTERS:
        status_filter = SchemaConflict.Status.PENDING

    q = (request.GET.get("q") or "").strip()

    qs = SchemaConflict.objects.select_related(
        "structure",
        "structure__datasource",
        "probe_node",
        "resolved_by",
    ).order_by("-created_at")

    if status_filter != "ALL":
        qs = qs.filter(status=status_filter)

    if q:
        qs = qs.filter(
            Q(structure__name__icontains=q)
            | Q(structure__datasource__name__icontains=q)
            | Q(structure__datasource__code__icontains=q)
            | Q(field_name__icontains=q)
        )

    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get("page") or 1)

    query_params = {}
    if status_filter:
        query_params["status"] = status_filter
    if q:
        query_params["q"] = q

    counts = {
        "pending": SchemaConflict.objects.filter(status=SchemaConflict.Status.PENDING).count(),
        "resolved": SchemaConflict.objects.filter(status=SchemaConflict.Status.RESOLVED).count(),
        "ignored": SchemaConflict.objects.filter(status=SchemaConflict.Status.IGNORED).count(),
        "all": SchemaConflict.objects.count(),
    }

    return render(
        request,
        "panel/schema_conflicts/conflict_list.html",
        {
            "page_obj": page_obj,
            "status_filter": status_filter,
            "q": q,
            "counts": counts,
            "pagination_query": urlencode(query_params),
            "status_choices": SchemaConflict.Status.choices,
        },
    )


def _apply_accept_source(conflict: SchemaConflict, field: DataSourceField | None, now) -> None:
    """Aplica el estado reportado por el motor origen (Theirs) al catálogo."""
    structure = conflict.structure
    source_val = conflict.source_value if isinstance(conflict.source_value, dict) else {}

    if conflict.conflict_type == SchemaConflict.ConflictType.TABLE_DROPPED:
        structure.is_dropped_in_source = True
        structure.dropped_at = structure.dropped_at or now
        structure.status = DataSourceStructure.Status.DELETED
        structure.save(update_fields=["is_dropped_in_source", "dropped_at", "status"])
        return

    if field is None:
        return

    if conflict.conflict_type == SchemaConflict.ConflictType.FIELD_MISSING:
        field.status = DataSourceField.Status.DELETED
        field.is_missing_in_source = True
        field.missing_since = field.missing_since or now
        field.save(update_fields=["status", "is_missing_in_source", "missing_since"])
        return

    fields_to_update: list[str] = []
    if "type" in source_val:
        meta = dict(field.metadata or {})
        meta["native_type"] = source_val["type"]
        field.metadata = meta
        field.data_type = SchemaReconciliationService.map_data_type(str(source_val["type"]))
        fields_to_update.extend(["metadata", "data_type"])
    elif "data_type" in source_val and source_val["data_type"] in DataSourceField.DataType.values:
        field.data_type = source_val["data_type"]
        fields_to_update.append("data_type")

    if "is_nullable" in source_val:
        field.is_nullable = bool(source_val["is_nullable"])
        fields_to_update.append("is_nullable")

    if "description" in source_val:
        field.source_description = str(source_val["description"] or "")
        fields_to_update.append("source_description")

    if field.status == DataSourceField.Status.MISSING_IN_SOURCE:
        field.status = DataSourceField.Status.ACTIVE
        field.is_missing_in_source = False
        field.missing_since = None
        fields_to_update.extend(["status", "is_missing_in_source", "missing_since"])

    if fields_to_update:
        field.save(update_fields=list(dict.fromkeys(fields_to_update)))


def _apply_keep_catalog(conflict: SchemaConflict, field: DataSourceField | None) -> None:
    """Conserva o restaura el estado registrado en el catálogo (Ours)."""
    structure = conflict.structure
    catalog_val = conflict.catalog_value if isinstance(conflict.catalog_value, dict) else {}

    if conflict.conflict_type == SchemaConflict.ConflictType.TABLE_DROPPED:
        structure.is_dropped_in_source = False
        structure.dropped_at = None
        structure.status = DataSourceStructure.Status.ACTIVE
        structure.save(update_fields=["is_dropped_in_source", "dropped_at", "status"])
        return

    if field is None:
        return

    fields_to_update: list[str] = []
    if conflict.conflict_type == SchemaConflict.ConflictType.FIELD_MISSING:
        field.status = DataSourceField.Status.ACTIVE
        field.is_missing_in_source = False
        field.missing_since = None
        fields_to_update.extend(["status", "is_missing_in_source", "missing_since"])

    if "type" in catalog_val:
        meta = dict(field.metadata or {})
        meta["native_type"] = catalog_val["type"]
        field.metadata = meta
        field.data_type = SchemaReconciliationService.map_data_type(str(catalog_val["type"]))
        fields_to_update.extend(["metadata", "data_type"])
    elif "data_type" in catalog_val and catalog_val["data_type"] in DataSourceField.DataType.values:
        field.data_type = catalog_val["data_type"]
        fields_to_update.append("data_type")

    if "is_nullable" in catalog_val:
        field.is_nullable = bool(catalog_val["is_nullable"])
        fields_to_update.append("is_nullable")

    if "description" in catalog_val:
        field.description = str(catalog_val["description"] or "")
        fields_to_update.append("description")

    if fields_to_update:
        field.save(update_fields=list(dict.fromkeys(fields_to_update)))


def _apply_hybrid_merge(request, field: DataSourceField | None) -> None:
    """Aplica valores híbridos editados manualmente sobre el campo."""
    if field is None:
        return

    fields_to_update: list[str] = []
    hybrid_data_type = (request.POST.get("hybrid_data_type") or "").strip()
    if hybrid_data_type in DataSourceField.DataType.values:
        field.data_type = hybrid_data_type
        fields_to_update.append("data_type")

    if "hybrid_description" in request.POST:
        field.description = request.POST.get("hybrid_description", "").strip()
        fields_to_update.append("description")

    hybrid_nullable = request.POST.get("hybrid_is_nullable")
    if hybrid_nullable in ("true", "false"):
        field.is_nullable = hybrid_nullable == "true"
        fields_to_update.append("is_nullable")

    if field.status == DataSourceField.Status.MISSING_IN_SOURCE:
        field.status = DataSourceField.Status.ACTIVE
        field.is_missing_in_source = False
        field.missing_since = None
        fields_to_update.extend(["status", "is_missing_in_source", "missing_since"])

    if fields_to_update:
        field.save(update_fields=list(dict.fromkeys(fields_to_update)))


def conflict_resolve_view(request, pk: int):
    """Vista 3-way merge para revisar y resolver un conflicto de esquema."""
    if not can_access_panel(request.user):
        return render(request, "portal/acceso_denegado.html", status=403)

    conflict = get_object_or_404(
        SchemaConflict.objects.select_related(
            "structure",
            "structure__datasource",
            "probe_node",
            "resolved_by",
        ),
        pk=pk,
    )

    field = None
    if conflict.field_name:
        field = DataSourceField.objects.filter(
            structure=conflict.structure,
            name=conflict.field_name,
        ).first()

    if request.method == "POST":
        strategy = (request.POST.get("resolution_strategy") or "").strip()
        resolution_notes = (request.POST.get("resolution_notes") or "").strip()
        valid_strategies = set(SchemaConflict.ResolutionStrategy.values) | {"IGNORE"}

        if strategy not in valid_strategies:
            messages.error(request, "Debes seleccionar una estrategia de resolución válida.")
            return redirect("panel_schema_conflict_resolve", pk=conflict.pk)

        now = timezone.now()
        with transaction.atomic():
            conflict.resolution_notes = resolution_notes
            conflict.resolved_by = request.user
            conflict.resolved_at = now

            if strategy == "IGNORE":
                conflict.status = SchemaConflict.Status.IGNORED
                conflict.resolution_strategy = ""
            else:
                conflict.status = SchemaConflict.Status.RESOLVED
                conflict.resolution_strategy = strategy
                if strategy == SchemaConflict.ResolutionStrategy.ACCEPT_SOURCE:
                    _apply_accept_source(conflict, field, now)
                elif strategy == SchemaConflict.ResolutionStrategy.KEEP_CATALOG:
                    _apply_keep_catalog(conflict, field)
                elif strategy == SchemaConflict.ResolutionStrategy.HYBRID_MERGE:
                    _apply_hybrid_merge(request, field)

            conflict.save()

        messages.success(
            request,
            f"Conflicto en '{conflict.structure.name}' procesado correctamente.",
        )
        return redirect("panel_schema_conflicts")

    return render(
        request,
        "panel/schema_conflicts/conflict_resolve.html",
        {
            "conflict": conflict,
            "structure": conflict.structure,
            "ds": conflict.structure.datasource,
            "field": field,
            "strategy_choices": SchemaConflict.ResolutionStrategy.choices,
            "data_type_choices": DataSourceField.DataType.choices,
        },
    )

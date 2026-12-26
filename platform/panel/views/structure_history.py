"""
Vista de Time-Machine e historial de versiones para estructuras técnicas (Panel).

Capa: panel.views.structure_history
Propósito: Exponer la evolución cronológica de una estructura (DataSourceStructure),
incluyendo snapshots semánticos, deltas de volumetría, conflictos asociados y estado
de archivo cuando la tabla fue eliminada en el motor origen.
"""

from __future__ import annotations

from django.shortcuts import get_object_or_404, render

from core.models import DataSourceField, DataSourceStructure
from core.utils import can_edit_datasource
from core.utils.panel_permissions import can_access_panel


def structure_history_view(request, pk: int):
    """Renderiza el Time-Machine, KPIs de volumetría e historial de conflictos de una estructura."""
    structure = get_object_or_404(
        DataSourceStructure.objects.select_related(
            "datasource",
            "datasource__data_source_type",
            "parent",
        ),
        pk=pk,
    )

    if not (can_access_panel(request.user) or can_edit_datasource(request.user, structure.datasource)):
        return render(request, "portal/acceso_denegado.html", status=403)

    snapshots = list(
        structure.snapshots.select_related("probe_node").order_by("-created_at")
    )
    conflicts = list(
        structure.schema_conflicts.select_related("probe_node", "resolved_by").order_by("-created_at")
    )

    latest_snapshot = snapshots[0] if snapshots else None
    active_field_count = structure.fields.filter(status=DataSourceField.Status.ACTIVE).count()
    missing_field_count = structure.fields.filter(
        status=DataSourceField.Status.MISSING_IN_SOURCE
    ).count()

    timeline_events = [
        {"kind": "snapshot", "created_at": snap.created_at, "obj": snap}
        for snap in snapshots
    ] + [
        {"kind": "conflict", "created_at": conf.created_at, "obj": conf}
        for conf in conflicts
    ]
    timeline_events.sort(key=lambda item: item["created_at"], reverse=True)

    return render(
        request,
        "panel/catalog/structure_history.html",
        {
            "structure": structure,
            "ds": structure.datasource,
            "snapshots": snapshots,
            "conflicts": conflicts,
            "timeline_events": timeline_events,
            "latest_snapshot": latest_snapshot,
            "latest_row_count": latest_snapshot.row_count if latest_snapshot else None,
            "latest_size_bytes": latest_snapshot.size_bytes if latest_snapshot else None,
            "latest_delta_rows": latest_snapshot.delta_rows if latest_snapshot else 0,
            "latest_delta_bytes": latest_snapshot.delta_bytes if latest_snapshot else 0,
            "active_field_count": active_field_count,
            "missing_field_count": missing_field_count,
        },
    )

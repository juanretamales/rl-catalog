"""
Endpoint de ingesta y sincronización de esquemas desde RL Probe.
"""

from __future__ import annotations

from typing import Any

from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from api.serializers.schema_sync import (
    SchemaSyncRequestSerializer,
    SchemaSyncResponseSerializer,
)
from core.models import DataSource, DataSourceStructure, RLProbeNode
from core.services.probe_enrollment import ProbeAuthError, verify_probe_ed25519_request
from core.services.schema import SchemaReconciliationService


class ProbeSchemaSyncView(APIView):
    """
    Recibe el reporte técnico de estructura y métricas desde `rl-probe`
    (o desde un usuario staff autenticado) y ejecuta `SchemaReconciliationService`.
    """

    permission_classes = [permissions.AllowAny]

    def _authenticate_caller(self, request) -> tuple[RLProbeNode | None, Response | None]:
        """
        Autoriza la petición mediante:
        1. Usuario staff autenticado (Knox/Session), o
        2. Firma Ed25519 válida de un RLProbeNode (`verify_probe_ed25519_request`).
        """
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            if not user.is_staff:
                return None, Response(
                    {
                        "detail": "Solo usuarios staff o Probes autenticados pueden sincronizar esquemas.",
                        "code": "forbidden",
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )
            return None, None

        try:
            node = verify_probe_ed25519_request(request)
        except ProbeAuthError as exc:
            return None, Response(
                {"detail": exc.message, "code": exc.code},
                status=exc.status_code,
            )
        return node, None

    @staticmethod
    def _resolve_structure(item: dict[str, Any]) -> DataSourceStructure:
        structure_id = item.get("structure_id")
        if structure_id is not None:
            return get_object_or_404(
                DataSourceStructure.objects.select_related("datasource"),
                pk=structure_id,
            )

        datasource = get_object_or_404(DataSource, code=item["datasource_code"])
        structure, _ = DataSourceStructure.objects.get_or_create(
            datasource=datasource,
            name=item["structure_name"],
            kind=item.get("structure_kind") or DataSourceStructure.Kind.TABLE,
            defaults={
                "display_name": item["structure_name"],
                "path": item.get("path", ""),
                "status": DataSourceStructure.Status.ACTIVE,
            },
        )
        return structure

    @extend_schema(
        tags=["Probes"],
        summary="Sincronizar esquema y volumetría desde RL Probe",
        request=SchemaSyncRequestSerializer,
        responses={
            200: SchemaSyncResponseSerializer,
            400: OpenApiResponse(description="Payload inválido"),
            401: OpenApiResponse(description="Credenciales o firma Ed25519 ausente o inválida"),
            403: OpenApiResponse(description="Usuario sin permisos o estado de llave rechazado"),
            404: OpenApiResponse(description="DataSource o DataSourceStructure no encontrado"),
        },
    )
    def post(self, request):
        probe_node, error_response = self._authenticate_caller(request)
        if error_response is not None:
            return error_response

        serializer = SchemaSyncRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if "structures" in data and data["structures"] is not None:
            results = []
            for item in data["structures"]:
                structure = self._resolve_structure(item)
                res = SchemaReconciliationService.reconcile(
                    structure=structure,
                    incoming_fields=item.get("fields", []),
                    incoming_row_count=item.get("row_count"),
                    incoming_size_bytes=item.get("size_bytes"),
                    probe_node=probe_node,
                    is_dropped_in_source=item.get("is_dropped_in_source", False),
                )
                results.append(res)
            return Response(
                {"synced_count": len(results), "results": results},
                status=status.HTTP_200_OK,
            )

        structure = self._resolve_structure(data)
        result = SchemaReconciliationService.reconcile(
            structure=structure,
            incoming_fields=data.get("fields", []),
            incoming_row_count=data.get("row_count"),
            incoming_size_bytes=data.get("size_bytes"),
            probe_node=probe_node,
            is_dropped_in_source=data.get("is_dropped_in_source", False),
        )
        return Response(result, status=status.HTTP_200_OK)

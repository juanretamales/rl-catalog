"""
Endpoints de Enrollment y rotación de llaves Ed25519 para RL Probe.
"""

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from api.serializers.probe_enrollment import (
    ProbeEnrollRequestSerializer,
    ProbeEnrollResponseSerializer,
    ProbeKeyringResponseSerializer,
    ProbeRotateKeyRequestSerializer,
    ProbeRotateKeyResponseSerializer,
)
from core.services.probe_enrollment import (
    EnrollmentError,
    ProbeAuthError,
    enroll_probe,
    get_platform_keyring,
    rotate_probe_key,
    verify_probe_ed25519_request,
)


def _extract_bearer_token(request) -> str:
    auth_header = (request.headers.get("Authorization") or "").strip()
    if not auth_header:
        return ""
    parts = auth_header.split(None, 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return ""
    return parts[1].strip()


class ProbeEnrollView(APIView):
    """
    Vincula un RL Probe mediante token efímero de un solo uso
    (`Authorization: Bearer rlp_enroll_...`) y registra su clave pública Ed25519.
    """

    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Probes"],
        summary="Enrolar RL Probe (Ed25519)",
        request=ProbeEnrollRequestSerializer,
        responses={
            200: ProbeEnrollResponseSerializer,
            400: OpenApiResponse(description="Payload o clave pública inválida"),
            401: OpenApiResponse(description="Token ausente, expirado, revocado o reutilizado"),
        },
    )
    def post(self, request):
        raw_token = _extract_bearer_token(request)
        if not raw_token:
            return Response(
                {
                    "detail": "Se requiere Authorization: Bearer <token>.",
                    "code": "missing_bearer_token",
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        serializer = ProbeEnrollRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            result = enroll_probe(
                raw_token,
                probe_id=data["probe_id"],
                probe_public_key=data["probe_public_key"],
                base_url=data.get("base_url", ""),
                probe_version=data.get("probe_version", ""),
                name=data.get("name", ""),
                code=data.get("code", ""),
            )
        except EnrollmentError as exc:
            return Response(
                {"detail": exc.message, "code": exc.code},
                status=exc.status_code,
            )

        resp_serializer = ProbeEnrollResponseSerializer(result)
        return Response(resp_serializer.data, status=status.HTTP_200_OK)


class ProbeRotateKeyView(APIView):
    """
    Rota la clave pública Ed25519 de un Probe autenticado (`ACTIVE` o `GRACE`).
    """

    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Probes"],
        summary="Rotar clave Ed25519 de RL Probe",
        request=ProbeRotateKeyRequestSerializer,
        responses={
            200: ProbeRotateKeyResponseSerializer,
            400: OpenApiResponse(description="Clave pública inválida"),
            401: OpenApiResponse(description="Firma Ed25519 inválida o ausente"),
            403: OpenApiResponse(description="Estado de llave rechazado (REVOKED/EXPIRED)"),
        },
    )
    def post(self, request):
        try:
            node = verify_probe_ed25519_request(request)
        except ProbeAuthError as exc:
            return Response(
                {"detail": exc.message, "code": exc.code},
                status=exc.status_code,
            )

        serializer = ProbeRotateKeyRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            result = rotate_probe_key(
                node,
                new_probe_public_key=data["resolved_public_key"],
                probe_version=data.get("probe_version", ""),
            )
        except EnrollmentError as exc:
            return Response(
                {"detail": exc.message, "code": exc.code},
                status=exc.status_code,
            )

        resp_serializer = ProbeRotateKeyResponseSerializer(result)
        return Response(resp_serializer.data, status=status.HTTP_200_OK)


class ProbeKeyringView(APIView):
    """
    Retorna el keyring de llaves públicas de RL Catalog para un Probe
    autenticado mediante firma Ed25519 (`ACTIVE` o `GRACE`).
    """

    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Probes"],
        summary="Obtener keyring de RL Catalog",
        responses={
            200: ProbeKeyringResponseSerializer,
            401: OpenApiResponse(description="Firma Ed25519 inválida o ausente"),
            403: OpenApiResponse(description="Estado de llave rechazado (REVOKED/EXPIRED)"),
        },
    )
    def get(self, request):
        try:
            node = verify_probe_ed25519_request(request)
        except ProbeAuthError as exc:
            return Response(
                {"detail": exc.message, "code": exc.code},
                status=exc.status_code,
            )

        result = get_platform_keyring(node)
        resp_serializer = ProbeKeyringResponseSerializer(result)
        return Response(resp_serializer.data, status=status.HTTP_200_OK)

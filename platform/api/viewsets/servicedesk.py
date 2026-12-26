from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import models

from servicedesk.models import AccessRequest
from api.serializers.servicedesk import AccessRequestSerializer
from servicedesk.services.access_request_service import approve_access_request, reject_access_request, is_valid_reviewer

class AccessRequestViewSet(viewsets.ModelViewSet):
    """
    ViewSet para manejar Access Requests desde la API.
    """
    queryset = AccessRequest.objects.none()
    serializer_class = AccessRequestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return AccessRequest.objects.none()
        user = self.request.user
        if user.is_staff:
            return AccessRequest.objects.all().order_by('-created_at')
        
        # O devuelve las solicitadas por/para el usuario o las que puede revisar
        return AccessRequest.objects.filter(
            models.Q(requester=user) | 
            models.Q(target_user=user) | 
            models.Q(datasource__responsibility_assignments__user=user, 
                     datasource__responsibility_assignments__role__code__in=['DATA_OWNER', 'DATA_STEWARD'])
        ).distinct().order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(requester=self.request.user, target_user=self.request.user, status=AccessRequest.Status.REQUESTED)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        access_request = self.get_object()
        if access_request.status != AccessRequest.Status.REQUESTED:
            return Response({"detail": "La solicitud no está en estado REQUESTED."}, status=status.HTTP_400_BAD_REQUEST)
            
        if not is_valid_reviewer(request.user, access_request.datasource):
            return Response({"detail": "No tienes permisos para revisar esta solicitud."}, status=status.HTTP_403_FORBIDDEN)
            
        comment = request.data.get('review_comment')
        provisioned_account = request.data.get('provisioned_account')
        
        try:
            approve_access_request(access_request, request.user, comment, provisioned_account)
            return Response({"detail": "Solicitud aprobada correctamente."}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        access_request = self.get_object()
        if access_request.status != AccessRequest.Status.REQUESTED:
            return Response({"detail": "La solicitud no está en estado REQUESTED."}, status=status.HTTP_400_BAD_REQUEST)
            
        if not is_valid_reviewer(request.user, access_request.datasource):
            return Response({"detail": "No tienes permisos para revisar esta solicitud."}, status=status.HTTP_403_FORBIDDEN)
            
        comment = request.data.get('review_comment')
        
        try:
            reject_access_request(access_request, request.user, comment)
            return Response({"detail": "Solicitud rechazada."}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

from core.models import DataSourcePermissionGrant
from api.serializers import DataSourcePermissionGrantSerializer
from api.viewsets.base import CoreModelViewSet

class DataSourcePermissionGrantViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar permisos explícitos sobre DataSources.
    EN: ViewSet to manage explicit permissions over DataSources.
    """
    queryset = DataSourcePermissionGrant.objects.all()
    serializer_class = DataSourcePermissionGrantSerializer

    def perform_create(self, serializer):
        from django.utils import timezone
        from core.models import DataSourcePermissionEvent
        grant = serializer.save(
            granted_by=self.request.user,
            granted_at=timezone.now()
        )
        DataSourcePermissionEvent.objects.create(
            grant=grant,
            event_type=DataSourcePermissionEvent.EventType.GRANT,
            actor=self.request.user,
            timestamp=timezone.now(),
            reason="Permiso concedido vía API."
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        from django.utils import timezone
        from core.models import DataSourcePermissionEvent
        instance.status = instance.Status.REVOKED
        instance.revoked_by = self.request.user
        instance.revoked_at = timezone.now()
        instance.reason = "Revocación lógica vía API."
        instance.save()
        
        DataSourcePermissionEvent.objects.create(
            grant=instance,
            event_type=DataSourcePermissionEvent.EventType.REVOKE,
            actor=self.request.user,
            timestamp=timezone.now(),
            reason=instance.reason
        )
        return __import__("rest_framework").response.Response(status=__import__("rest_framework").status.HTTP_204_NO_CONTENT)

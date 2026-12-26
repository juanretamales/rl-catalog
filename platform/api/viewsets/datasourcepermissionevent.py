from core.models import DataSourcePermissionEvent
from api.serializers import DataSourcePermissionEventSerializer
from api.viewsets.base import CoreModelViewSet

class DataSourcePermissionEventViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar eventos de cambios en permisos.
    EN: ViewSet to manage permission change events.
    """
    queryset = DataSourcePermissionEvent.objects.all()
    serializer_class = DataSourcePermissionEventSerializer

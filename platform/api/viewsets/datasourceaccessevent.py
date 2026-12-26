from core.models import DataSourceAccessEvent
from api.serializers import DataSourceAccessEventSerializer
from api.viewsets.base import CoreModelViewSet

class DataSourceAccessEventViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar eventos de accesos y auditoría técnica.
    EN: ViewSet to manage access events and technical audits.
    """
    queryset = DataSourceAccessEvent.objects.all()
    serializer_class = DataSourceAccessEventSerializer

from core.models import DataSourceType
from api.serializers import DataSourceTypeSerializer
from api.viewsets.base import CoreModelViewSet

class DataSourceTypeViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar tipos de fuentes de datos.
    EN: ViewSet to manage data source types.
    """
    queryset = DataSourceType.objects.all()
    serializer_class = DataSourceTypeSerializer

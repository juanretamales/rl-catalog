from core.models import DataDomain
from api.serializers import DataDomainSerializer
from api.viewsets.base import CoreModelViewSet

class DataDomainViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar dominios de datos.
    EN: ViewSet to manage data domains.
    """
    queryset = DataDomain.objects.all()
    serializer_class = DataDomainSerializer

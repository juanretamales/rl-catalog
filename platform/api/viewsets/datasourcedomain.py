from core.models import DataSourceDomain
from api.serializers import DataSourceDomainSerializer
from api.viewsets.base import CoreModelViewSet

class DataSourceDomainViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar la pertenencia de DataSources a dominios de negocio.
    EN: ViewSet to manage data domain relationships of DataSources.
    """
    queryset = DataSourceDomain.objects.all()
    serializer_class = DataSourceDomainSerializer

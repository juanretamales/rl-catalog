from core.models import DataSourceOrganization
from api.serializers import DataSourceOrganizationSerializer
from api.viewsets.base import CoreModelViewSet

class DataSourceOrganizationViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar la pertenencia organizacional de los DataSources.
    EN: ViewSet to manage organizational membership of DataSources.
    """
    queryset = DataSourceOrganization.objects.all()
    serializer_class = DataSourceOrganizationSerializer

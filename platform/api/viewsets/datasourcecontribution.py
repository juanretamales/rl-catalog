from core.models import DataSourceContribution
from api.serializers import DataSourceContributionSerializer
from api.viewsets.base import CoreModelViewSet

class DataSourceContributionViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar contribuciones de usuarios a DataSources.
    EN: ViewSet to manage user contributions to DataSources.
    """
    queryset = DataSourceContribution.objects.all()
    serializer_class = DataSourceContributionSerializer

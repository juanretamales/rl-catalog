from core.models import DataSourceStructure
from api.serializers import DataSourceStructureSerializer
from api.viewsets.base import CoreModelViewSet

class DataSourceStructureViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar estructuras técnicas de DataSource.
    EN: ViewSet to manage DataSource technical structures.
    """
    queryset = DataSourceStructure.objects.all()
    serializer_class = DataSourceStructureSerializer

    def get_queryset(self):
        qs = super().get_queryset().select_related("datasource")
        from core.utils.datasource_visibility import filter_visible_datasources
        from core.models import DataSource
        visible_ds = filter_visible_datasources(DataSource.objects.all(), self.request.user)
        return qs.filter(datasource__in=visible_ds).order_by("id")

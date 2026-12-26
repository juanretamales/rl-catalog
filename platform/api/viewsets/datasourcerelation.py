from core.models import DataSourceRelation
from api.serializers import DataSourceRelationSerializer
from api.viewsets.base import CoreModelViewSet

class DataSourceRelationViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar relaciones entre DataSources.
    EN: ViewSet to manage relations between DataSources.
    """
    queryset = DataSourceRelation.objects.all()
    serializer_class = DataSourceRelationSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        from core.utils.datasource_visibility import filter_visible_datasources
        from core.models import DataSource
        visible_ds = filter_visible_datasources(DataSource.objects.all(), self.request.user)
        return qs.filter(from_datasource__in=visible_ds, to_datasource__in=visible_ds)

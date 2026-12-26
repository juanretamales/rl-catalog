from core.models import DataSourceField
from api.serializers import DataSourceFieldSerializer
from api.viewsets.base import CoreModelViewSet

class DataSourceFieldViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar campos estructurales de DataSource.
    EN: ViewSet to manage DataSource structural fields.
    """
    queryset = DataSourceField.objects.all()
    serializer_class = DataSourceFieldSerializer

    def get_queryset(self):
        qs = super().get_queryset().select_related("structure", "structure__datasource")
        from core.utils.datasource_visibility import filter_visible_datasources
        from core.models import DataSource
        visible_ds = filter_visible_datasources(DataSource.objects.all(), self.request.user)
        return qs.filter(structure__datasource__in=visible_ds).order_by("id")

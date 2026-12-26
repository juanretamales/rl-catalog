from core.models import DataSourceAttachment
from api.serializers import DataSourceAttachmentSerializer
from api.viewsets.base import CoreModelViewSet

class DataSourceAttachmentViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar adjuntos de DataSource.
    EN: ViewSet to manage DataSource attachments.
    """
    queryset = DataSourceAttachment.objects.all()
    serializer_class = DataSourceAttachmentSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        from core.utils.datasource_visibility import filter_visible_datasources
        from core.models import DataSource
        visible_ds = filter_visible_datasources(DataSource.objects.all(), self.request.user)
        return qs.filter(datasource__in=visible_ds)

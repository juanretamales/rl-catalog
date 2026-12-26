from core.models import Tag
from api.serializers import TagSerializer
from api.viewsets.base import CoreModelViewSet

class TagViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar tags libres.
    EN: ViewSet to manage free-form tags.
    """
    queryset = Tag.objects.exclude(status=Tag.Status.DELETED)
    serializer_class = TagSerializer

from core.models import VisibilityLevel
from api.serializers import VisibilityLevelSerializer
from api.viewsets.base import CoreModelViewSet

class VisibilityLevelViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar niveles de visibilidad base.
    EN: ViewSet to manage base visibility levels.
    """
    queryset = VisibilityLevel.objects.all()
    serializer_class = VisibilityLevelSerializer

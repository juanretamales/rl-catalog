from core.models import PublicShareLink
from api.serializers import PublicShareLinkSerializer
from api.viewsets.base import CoreModelViewSet

class PublicShareLinkViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar enlaces de compartición pública.
    EN: ViewSet to manage public share links.
    """
    queryset = PublicShareLink.objects.all()
    serializer_class = PublicShareLinkSerializer

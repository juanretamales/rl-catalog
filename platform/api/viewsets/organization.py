from core.models import Organization
from api.serializers import OrganizationSerializer
from api.viewsets.base import CoreModelViewSet

class OrganizationViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar unidades organizacionales.
    EN: ViewSet to manage organizational units.
    """
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer

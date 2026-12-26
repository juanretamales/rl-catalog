from core.models import ArtifactRole
from api.serializers import ArtifactRoleSerializer
from api.viewsets.base import CoreModelViewSet

class ArtifactRoleViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar roles de artefactos.
    EN: ViewSet to manage artifact roles.
    """
    queryset = ArtifactRole.objects.all()
    serializer_class = ArtifactRoleSerializer

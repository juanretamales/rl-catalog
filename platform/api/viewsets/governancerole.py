from core.models import GovernanceRole
from api.serializers import GovernanceRoleSerializer
from api.viewsets.base import CoreModelViewSet

class GovernanceRoleViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar roles de gobierno y administración de datos.
    EN: ViewSet to manage data governance and stewardship roles.
    """
    queryset = GovernanceRole.objects.all()
    serializer_class = GovernanceRoleSerializer

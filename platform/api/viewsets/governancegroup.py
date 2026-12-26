from core.models import GovernanceGroup
from api.serializers import GovernanceGroupSerializer
from api.viewsets.base import CoreModelViewSet


class GovernanceGroupViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar grupos y comités de gobernanza DAMA.
    EN: ViewSet to manage DAMA governance groups and committees.
    """

    queryset = GovernanceGroup.objects.all()
    serializer_class = GovernanceGroupSerializer

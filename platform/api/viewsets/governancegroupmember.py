from core.models import GovernanceGroupMember
from api.serializers import GovernanceGroupMemberSerializer
from api.viewsets.base import CoreModelViewSet


class GovernanceGroupMemberViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar membresías de comités de gobernanza DAMA.
    EN: ViewSet to manage DAMA governance committee memberships.
    """

    queryset = GovernanceGroupMember.objects.select_related("group", "user", "role").all()
    serializer_class = GovernanceGroupMemberSerializer

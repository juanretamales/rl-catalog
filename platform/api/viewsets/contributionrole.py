from core.models import ContributionRole
from api.serializers import ContributionRoleSerializer
from api.viewsets.base import CoreModelViewSet

class ContributionRoleViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar roles de contribución técnica.
    EN: ViewSet to manage technical contribution roles.
    """
    queryset = ContributionRole.objects.all()
    serializer_class = ContributionRoleSerializer

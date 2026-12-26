from core.models import DataSourceResponsibilityAssignment
from api.serializers import DataSourceResponsibilityAssignmentSerializer
from api.viewsets.base import CoreModelViewSet

class DataSourceResponsibilityAssignmentViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar asignaciones de responsabilidad (roles de gobernanza).
    EN: ViewSet to manage responsibility assignments (governance roles).
    """
    queryset = DataSourceResponsibilityAssignment.objects.all()
    serializer_class = DataSourceResponsibilityAssignmentSerializer

from core.models import User
from api.serializers import UserSerializer
from api.viewsets.base import CoreModelViewSet

class UserViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar usuarios del sistema.
    EN: ViewSet to manage system users.
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer

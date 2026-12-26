from core.models import Licence
from api.serializers import LicenceSerializer
from api.viewsets.base import CoreModelViewSet

class LicenceViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar licencias de uso de datos.
    EN: ViewSet to manage data usage licenses.
    """
    queryset = Licence.objects.all()
    serializer_class = LicenceSerializer

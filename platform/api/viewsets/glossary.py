from core.models import Glossary
from api.serializers import GlossarySerializer
from api.viewsets.base import CoreModelViewSet

class GlossaryViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar glosarios de términos institucionales.
    EN: ViewSet to manage institutional term glossaries.
    """
    queryset = Glossary.objects.all()
    serializer_class = GlossarySerializer

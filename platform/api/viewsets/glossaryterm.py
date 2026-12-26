from core.models import GlossaryTerm
from api.serializers import GlossaryTermSerializer
from api.viewsets.base import CoreModelViewSet

class GlossaryTermViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar términos de glosario.
    EN: ViewSet to manage glossary terms.
    """
    queryset = GlossaryTerm.objects.all()
    serializer_class = GlossaryTermSerializer

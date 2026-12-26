from core.models import Artifact
from api.serializers import ArtifactSerializer
from api.viewsets.base import CoreModelViewSet

class ArtifactViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar artefactos (procesos ETL, Power BI, Notebooks).
    EN: ViewSet to manage artifacts (ETL pipelines, reports, notebooks).
    """
    queryset = Artifact.objects.all()
    serializer_class = ArtifactSerializer

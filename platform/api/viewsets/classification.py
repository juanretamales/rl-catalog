from core.models.classification import Classification, ClassificationOption, DataSourceClassification, DataSourceFieldClassification
from api.serializers import (
    ClassificationSerializer,
    ClassificationOptionSerializer,
    DataSourceClassificationSerializer,
    DataSourceFieldClassificationSerializer,
)
from api.viewsets.base import CoreModelViewSet

class ClassificationViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar dimensiones formales de clasificación.
    EN: ViewSet to manage formal classification dimensions.
    """
    queryset = Classification.objects.all()
    serializer_class = ClassificationSerializer


class ClassificationOptionViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar las opciones de cada clasificación.
    EN: ViewSet to manage classification options.
    """
    queryset = ClassificationOption.objects.all()
    serializer_class = ClassificationOptionSerializer


class DataSourceClassificationViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar la asignación de clasificaciones a DataSources.
    EN: ViewSet to manage classification assignments on DataSources.
    """
    queryset = DataSourceClassification.objects.all()
    serializer_class = DataSourceClassificationSerializer


class DataSourceFieldClassificationViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar la asignación de clasificaciones a Campos (Fields).
    EN: ViewSet to manage classification assignments on DataSourceFields.
    """
    queryset = DataSourceFieldClassification.objects.all()
    serializer_class = DataSourceFieldClassificationSerializer

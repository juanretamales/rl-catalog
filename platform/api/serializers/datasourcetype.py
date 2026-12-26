from rest_framework import serializers
from core.models import DataSourceType

class DataSourceTypeSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataSourceType.
    EN: Serializer for the DataSourceType model.
    """
    class Meta:
        model = DataSourceType
        fields = "__all__"
        ref_name = "ApiDataSourceType"

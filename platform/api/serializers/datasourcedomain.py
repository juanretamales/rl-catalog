from rest_framework import serializers
from core.models import DataSourceDomain

class DataSourceDomainSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataSourceDomain.
    EN: Serializer for the DataSourceDomain model.
    """
    class Meta:
        model = DataSourceDomain
        fields = "__all__"

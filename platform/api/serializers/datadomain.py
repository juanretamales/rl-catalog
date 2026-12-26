from rest_framework import serializers
from core.models import DataDomain

class DataDomainSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataDomain.
    EN: Serializer for the DataDomain model.
    """
    class Meta:
        model = DataDomain
        fields = "__all__"

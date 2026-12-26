from rest_framework import serializers
from core.models import DataSourceOrganization

class DataSourceOrganizationSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataSourceOrganization.
    EN: Serializer for the DataSourceOrganization model.
    """
    class Meta:
        model = DataSourceOrganization
        fields = "__all__"

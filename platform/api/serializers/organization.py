from rest_framework import serializers
from core.models import Organization

class OrganizationSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo Organization.
    EN: Serializer for the Organization model.
    """
    class Meta:
        model = Organization
        fields = "__all__"

from rest_framework import serializers
from core.models import ArtifactRole

class ArtifactRoleSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo ArtifactRole.
    EN: Serializer for the ArtifactRole model.
    """
    class Meta:
        model = ArtifactRole
        fields = "__all__"

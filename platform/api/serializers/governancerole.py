from rest_framework import serializers
from core.models import GovernanceRole

class GovernanceRoleSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo GovernanceRole.
    EN: Serializer for the GovernanceRole model.
    """
    class Meta:
        model = GovernanceRole
        fields = "__all__"

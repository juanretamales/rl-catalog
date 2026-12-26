from rest_framework import serializers
from core.models import ContributionRole

class ContributionRoleSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo ContributionRole.
    EN: Serializer for the ContributionRole model.
    """
    class Meta:
        model = ContributionRole
        fields = "__all__"

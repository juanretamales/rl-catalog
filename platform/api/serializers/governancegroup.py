from rest_framework import serializers
from core.models import GovernanceGroup


class GovernanceGroupSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo GovernanceGroup (comités DAMA).
    EN: Serializer for the GovernanceGroup model.
    """

    class Meta:
        model = GovernanceGroup
        fields = "__all__"

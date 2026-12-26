from rest_framework import serializers
from core.models import GovernanceGroupMember


class GovernanceGroupMemberSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo GovernanceGroupMember.
    EN: Serializer for the GovernanceGroupMember model.
    """

    is_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = GovernanceGroupMember
        fields = "__all__"

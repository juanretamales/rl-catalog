from rest_framework import serializers
from core.models import PublicShareLink

class PublicShareLinkSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo PublicShareLink.
    EN: Serializer for the PublicShareLink model.
    """
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = PublicShareLink
        fields = "__all__"
        extra_kwargs = {
            "password_hash": {"write_only": True}
        }

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["created_by"] = request.user
        return super().create(validated_data)

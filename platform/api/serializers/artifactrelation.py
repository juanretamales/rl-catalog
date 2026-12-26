from rest_framework import serializers
from core.models import ArtifactRelation

class ArtifactRelationSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo ArtifactRelation.
    EN: Serializer for the ArtifactRelation model.
    """
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)
    updated_by = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = ArtifactRelation
        fields = "__all__"

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["created_by"] = request.user
            validated_data["updated_by"] = request.user
        return super().create(validated_data)

    def update(self, instance, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["updated_by"] = request.user
        return super().update(instance, validated_data)

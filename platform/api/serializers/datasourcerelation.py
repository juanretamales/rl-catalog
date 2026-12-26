from rest_framework import serializers
from core.models import DataSourceRelation

class DataSourceRelationSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataSourceRelation.
    EN: Serializer for the DataSourceRelation model.
    """
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)
    updated_by = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = DataSourceRelation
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

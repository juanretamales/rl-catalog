from rest_framework import serializers
from core.models import DataSourcePermissionGrant

class DataSourcePermissionGrantSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataSourcePermissionGrant.
    EN: Serializer for the DataSourcePermissionGrant model.
    """
    granted_by = serializers.PrimaryKeyRelatedField(read_only=True)
    changed_by = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = DataSourcePermissionGrant
        fields = "__all__"

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["granted_by"] = request.user
            validated_data["changed_by"] = request.user
        return super().create(validated_data)

    def update(self, instance, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["changed_by"] = request.user
        return super().update(instance, validated_data)

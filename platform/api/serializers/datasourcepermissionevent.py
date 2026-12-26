from rest_framework import serializers
from core.models import DataSourcePermissionEvent

class DataSourcePermissionEventSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataSourcePermissionEvent.
    EN: Serializer for the DataSourcePermissionEvent model.
    """
    actor = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = DataSourcePermissionEvent
        fields = "__all__"

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["actor"] = request.user
        return super().create(validated_data)

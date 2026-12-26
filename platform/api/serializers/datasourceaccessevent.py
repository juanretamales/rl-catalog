from rest_framework import serializers
from core.models import DataSourceAccessEvent

class DataSourceAccessEventSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataSourceAccessEvent.
    EN: Serializer for the DataSourceAccessEvent model.
    """
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = DataSourceAccessEvent
        fields = "__all__"

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["user"] = request.user
        return super().create(validated_data)

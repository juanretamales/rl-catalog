from rest_framework import serializers
from core.models import DataSourceContribution

class DataSourceContributionSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataSourceContribution.
    EN: Serializer for the DataSourceContribution model.
    """
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = DataSourceContribution
        fields = "__all__"

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["created_by"] = request.user
        return super().create(validated_data)

from rest_framework import serializers
from core.models import DataSourceResponsibilityAssignment

class DataSourceResponsibilityAssignmentSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataSourceResponsibilityAssignment.
    EN: Serializer for the DataSourceResponsibilityAssignment model.
    """
    assigned_by = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = DataSourceResponsibilityAssignment
        fields = "__all__"

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["assigned_by"] = request.user
        return super().create(validated_data)

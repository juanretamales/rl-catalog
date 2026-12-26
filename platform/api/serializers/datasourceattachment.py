from rest_framework import serializers
from core.models import DataSourceAttachment

class DataSourceAttachmentSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataSourceAttachment.
    EN: Serializer for the DataSourceAttachment model.
    """
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)
    status = serializers.CharField(read_only=True)
    kind = serializers.CharField(read_only=True)
    external_url = serializers.URLField(read_only=True, allow_null=True)
    file = serializers.CharField(source='file.name', read_only=True, allow_null=True)
    original_name = serializers.CharField(read_only=True)
    size_bytes = serializers.IntegerField(read_only=True, allow_null=True)
    attachment_code = serializers.CharField(read_only=True)

    class Meta:
        model = DataSourceAttachment
        fields = [
            "id", "code", "attachment_code", "title", "description", "purpose", 
            "datasource", "created_by", "created_at", "updated_at",
            "status", "kind", "external_url", "file", "original_name", "size_bytes"
        ]

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["created_by"] = request.user
        return super().create(validated_data)

from rest_framework import serializers
from core.models import Glossary

class GlossarySerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo Glossary.
    EN: Serializer for the Glossary model.
    """
    owner = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Glossary
        fields = "__all__"

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["owner"] = request.user
        return super().create(validated_data)

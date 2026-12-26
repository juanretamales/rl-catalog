from rest_framework import serializers
from core.models import Tag

class TagSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo Tag.
    EN: Serializer for the Tag model.
    """
    class Meta:
        model = Tag
        fields = "__all__"

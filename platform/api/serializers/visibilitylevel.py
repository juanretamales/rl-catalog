from rest_framework import serializers
from core.models import VisibilityLevel

class VisibilityLevelSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo VisibilityLevel.
    EN: Serializer for the VisibilityLevel model.
    """
    class Meta:
        model = VisibilityLevel
        fields = "__all__"

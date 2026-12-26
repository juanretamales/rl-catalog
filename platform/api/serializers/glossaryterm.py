from rest_framework import serializers
from core.models import GlossaryTerm

class GlossaryTermSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo GlossaryTerm.
    EN: Serializer for the GlossaryTerm model.
    """
    class Meta:
        model = GlossaryTerm
        fields = "__all__"

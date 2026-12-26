from rest_framework import serializers
from core.models import Licence

class LicenceSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo Licence.
    EN: Serializer for the Licence model.
    """
    class Meta:
        model = Licence
        fields = "__all__"

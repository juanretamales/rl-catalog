from rest_framework import serializers
from core.models import User

class UserSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo User.
    EN: Serializer for the User model.
    """
    class Meta:
        model = User
        fields = "__all__"
        extra_kwargs = {
            "password": {"write_only": True}
        }

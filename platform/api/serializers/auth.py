from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from django.contrib.auth import authenticate

class LoginSerializer(serializers.Serializer):
    """
    ES: Serializador para el inicio de sesión.
    EN: Serializer for user login.
    """
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username = attrs.get("username")
        password = attrs.get("password")

        user = authenticate(username=username, password=password)
        if not user:
            raise AuthenticationFailed("Credenciales inválidas.")

        if not user.is_active:
            raise PermissionDenied("Usuario inactivo.")

        attrs["user"] = user
        return attrs

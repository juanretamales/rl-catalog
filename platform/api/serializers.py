from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from core.models import (
    User,
    # DataSourceType,
    # DataSource,
    # Project,
    Organization,
    # Artifact,
    # DataSourceRelation,
    # ArtifactRelation,
    # DataSourceAccess,
    # DataSourceAccessRelation,
    # AccessRequest,
    # AccessRequestComment,
    # Attachment,
    # AuditLog,
    Tag,
    DataDomain
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = "__all__"

class DataDomainSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataDomain
        fields = "__all__"


# class DataSourceTypeSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = DataSourceType
#         fields = "__all__"


# class DataSourceSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = DataSource
#         fields = "__all__"


# class ProjectSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Project
#         fields = "__all__"
#         read_only_fields = ['created_by', 'updated_by', 'created_at', 'updated_at']


# class ArtifactSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Artifact
#         fields = "__all__"


# class DataSourceRelationSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = DataSourceRelation
#         fields = "__all__"


# class ArtifactRelationSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = ArtifactRelation
#         fields = "__all__"


# class DataSourceAccessSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = DataSourceAccess
#         fields = "__all__"


# class DataSourceAccessRelationSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = DataSourceAccessRelation
#         fields = "__all__"


# class AccessRequestSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = AccessRequest
#         fields = "__all__"


# class AccessRequestCommentSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = AccessRequestComment
#         fields = "__all__"


# class AttachmentSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Attachment
#         fields = "__all__"


# class AuditLogSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = AuditLog
#         fields = "__all__"

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = "__all__"

# class ProjectSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Project
#         fields = "__all__"

class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = "__all__"


# class AccessRequestCreateSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = AccessRequest
#         fields = ["id", "datasource", "target_user", "requested_level", "justification", "evidence_attachment"]

#     def create(self, validated_data):
#         request = self.context["request"]
#         validated_data["requester"] = request.user
#         return super().create(validated_data)

from django.contrib.auth import authenticate
from rest_framework import serializers, status

class LoginSerializer(serializers.Serializer):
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
from rest_framework import serializers
from core.models import (
    DataSourceType,
    DataSource,
    GovernanceRole,
    DataSourceResponsibilityAssignment,
    ContributionRole,
    DataSourceContribution,
    DataSourceAttachment,
    ArtifactRole,
    Artifact,
    DataSourcePermissionGrant,
    DataSourcePermissionEvent,
    DataSourceRelation,
    ArtifactRelation,
    # DataSourceAccess,
    # DataSourceAccessRelation,
    # AccessRequest,
    # AccessRequestComment,
    # Attachment,
    # AuditLog
)


class DataSourceTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSourceType
        fields = "__all__"


class DataSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSource
        fields = "__all__"


class GovernanceRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = GovernanceRole
        fields = "__all__"

class DataSourceResponsibilityAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSourceResponsibilityAssignment
        fields = "__all__"

class ContributionRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContributionRole
        fields = "__all__"

class DataSourceContributionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSourceContribution
        fields = "__all__"

class DataSourceAttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSourceAttachment
        fields = "__all__"

class ArtifactRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ArtifactRole
        fields = "__all__"

class ArtifactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Artifact
        fields = "__all__"

class DataSourcePermissionGrantSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSourcePermissionGrant
        fields = "__all__"

class DataSourcePermissionEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSourcePermissionEvent
        fields = "__all__"


class DataSourceRelationSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSourceRelation
        fields = "__all__"


class ArtifactRelationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ArtifactRelation
        fields = "__all__"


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


# class AccessRequestCreateSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = AccessRequest
#         fields = ["id", "datasource", "target_user", "requested_level", "justification", "evidence_attachment"]

#     def create(self, validated_data):
#         request = self.context["request"]
#         validated_data["requester"] = request.user
#         return super().create(validated_data)


class DataSourceFilteredSerializer(serializers.ModelSerializer):
    data_source_type_name = serializers.CharField(source="data_source_type.name", read_only=True)
    visibility_level_name = serializers.CharField(source="visibility_level.name", read_only=True, allow_null=True)
    created_by_username = serializers.CharField(source="created_by.username", read_only=True)

    class Meta:
        model = DataSource
        fields = [
            "id",
            "code",
            "name",
            "description",
            "content",
            "metadata",
            "tags",
            "status",
            "data_source_type",
            "data_source_type_name",
            "licence",
            "visibility_level",
            "visibility_level_name",
            "created_by",
            "created_by_username",
            "created_at",
        ]
        read_only_fields = ["id", "created_by", "created_at"]
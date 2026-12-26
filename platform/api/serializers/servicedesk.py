from rest_framework import serializers
from servicedesk.models import AccessRequest, AccessRequestComment
from api.serializers.user import UserSerializer
from api.serializers.datasource import DataSourceSummarySerializer

class AccessRequestCommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = AccessRequestComment
        fields = ['id', 'request', 'author', 'comment', 'created_at']
        read_only_fields = ['id', 'author', 'created_at']


class AccessRequestSerializer(serializers.ModelSerializer):
    datasource = DataSourceSummarySerializer(read_only=True)
    datasource_id = serializers.IntegerField(write_only=True)
    requester = UserSerializer(read_only=True)
    target_user = UserSerializer(read_only=True)
    reviewed_by = UserSerializer(read_only=True)
    comments = AccessRequestCommentSerializer(many=True, read_only=True)

    class Meta:
        model = AccessRequest
        fields = [
            'id', 'datasource', 'datasource_id', 'requester', 'target_user',
            'requested_level', 'justification', 'status', 'reviewed_by',
            'reviewed_at', 'review_comment', 'provisioned_account',
            'created_at', 'updated_at', 'comments'
        ]
        read_only_fields = [
            'id', 'requester', 'target_user', 'status', 'reviewed_by',
            'reviewed_at', 'created_at', 'updated_at'
        ]

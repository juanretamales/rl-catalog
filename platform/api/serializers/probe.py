from rest_framework import serializers
from core.models import RLProbeNode, DataSourceProbeLink, DataSourceProbeUser
from api.serializers.user import UserSerializer

class RLProbeNodeSerializer(serializers.ModelSerializer):
    """
    ES: Serializer para RLProbeNode. Oculta el auth_token por seguridad en lectura.
    EN: Serializer for RLProbeNode. Hides auth_token on read for security.
    """
    class Meta:
        model = RLProbeNode
        fields = [
            'id', 'code', 'name', 'base_url', 'probe_id', 'key_id', 'status',
            'auth_mode', 'key_status', 'key_expires_at', 'last_seen_at',
            'probe_version', 'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'auth_mode', 'key_status', 'key_expires_at',
            'last_seen_at', 'created_at', 'updated_at',
        ]

class DataSourceProbeLinkSerializer(serializers.ModelSerializer):
    """
    ES: Serializer para enlazar un DataSource a un Probe Target.
    EN: Serializer to link a DataSource to a Probe Target.
    """
    class Meta:
        model = DataSourceProbeLink
        fields = ['id', 'datasource', 'probe_node', 'probe_target', 'is_health_check_enabled', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

class DataSourceProbeUserSerializer(serializers.ModelSerializer):
    """
    ES: Serializer para mapear usuarios del Probe con usuarios de RL Catalog.
    EN: Serializer to map Probe users to RL Catalog users.
    """
    user_detail = UserSerializer(source='user', read_only=True)
    is_mapped = serializers.SerializerMethodField()

    class Meta:
        model = DataSourceProbeUser
        fields = [
            'id', 'datasource', 'probe_username', 'is_mapped', 
            'user', 'user_detail', 'first_seen_at', 'last_seen_at', 'is_active'
        ]
        read_only_fields = ['id', 'first_seen_at', 'last_seen_at']

    def get_is_mapped(self, obj) -> bool:
        return obj.user is not None

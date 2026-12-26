from rest_framework import serializers


class ProbeEnrollRequestSerializer(serializers.Serializer):
    probe_id = serializers.CharField(max_length=100)
    probe_public_key = serializers.CharField()
    base_url = serializers.URLField(max_length=500, required=False, allow_blank=True, default="")
    probe_version = serializers.CharField(max_length=50, required=False, allow_blank=True, default="")
    name = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")
    code = serializers.SlugField(max_length=100, required=False, allow_blank=True, default="")


class ProbeEnrollResponseSerializer(serializers.Serializer):
    probe_code = serializers.CharField()
    probe_id = serializers.CharField()
    key_id = serializers.CharField()
    rl_public_key = serializers.CharField()
    auth_mode = serializers.CharField()
    key_status = serializers.CharField()
    expires_at = serializers.DateTimeField()


class ProbeRotateKeyRequestSerializer(serializers.Serializer):
    probe_public_key = serializers.CharField(required=False, allow_blank=False)
    new_probe_public_key = serializers.CharField(required=False, allow_blank=False)
    probe_version = serializers.CharField(max_length=50, required=False, allow_blank=True, default="")

    def validate(self, attrs):
        key = attrs.get("new_probe_public_key") or attrs.get("probe_public_key")
        if not key:
            raise serializers.ValidationError(
                {"probe_public_key": "Se requiere 'probe_public_key' o 'new_probe_public_key'."}
            )
        attrs["resolved_public_key"] = key
        return attrs


class ProbeRotateKeyResponseSerializer(serializers.Serializer):
    key_id = serializers.CharField()
    rl_public_key = serializers.CharField()
    key_status = serializers.CharField()
    expires_at = serializers.DateTimeField()


class ProbeKeyringEntrySerializer(serializers.Serializer):
    key_id = serializers.CharField()
    public_key = serializers.CharField()
    status = serializers.CharField()
    expires_at = serializers.DateTimeField()


class ProbeKeyringResponseSerializer(serializers.Serializer):
    keys = ProbeKeyringEntrySerializer(many=True)

from rest_framework import serializers

from core.models import DataQualityMetric
from core.services.quality import record_quality_metric


class DataQualityMetricSerializer(serializers.ModelSerializer):
    """
    ES: Serializer para consultar y registrar métricas operativas de calidad de datos.
    EN: Serializer for querying and recording operational data quality metrics.
    """

    datasource_code = serializers.CharField(source="datasource.code", read_only=True)
    datasource_name = serializers.CharField(source="datasource.name", read_only=True)
    structure_name = serializers.CharField(
        source="structure.name",
        read_only=True,
        allow_null=True,
    )
    field_name = serializers.CharField(
        source="field.name",
        read_only=True,
        allow_null=True,
    )
    artifact_name = serializers.CharField(
        source="artifact.name",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = DataQualityMetric
        fields = [
            "id",
            "datasource",
            "datasource_code",
            "datasource_name",
            "structure",
            "structure_name",
            "field",
            "field_name",
            "artifact",
            "artifact_name",
            "metric_date",
            "null_rate",
            "duplicate_count",
            "duplicate_rate",
            "row_count",
            "size_bytes",
            "freshness_seconds",
            "quality_score",
            "status",
            "source_connector",
            "details",
            "measured_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "datasource_code",
            "datasource_name",
            "structure_name",
            "field_name",
            "artifact_name",
            "created_at",
            "updated_at",
        ]
        extra_kwargs = {
            "quality_score": {"required": False, "allow_null": True},
            "status": {"required": False},
            "measured_at": {"required": False},
        }

    def validate(self, attrs):
        errors: dict[str, str] = {}
        for field_name in ("null_rate", "duplicate_rate", "quality_score"):
            value = attrs.get(field_name)
            if value is not None and (value < 0.0 or value > 100.0):
                errors[field_name] = "El porcentaje debe estar entre 0.0 y 100.0."

        duplicate_count = attrs.get("duplicate_count")
        if duplicate_count is not None and duplicate_count < 0:
            errors["duplicate_count"] = "El conteo de duplicados no puede ser negativo."

        if errors:
            raise serializers.ValidationError(errors)
        return attrs

    def create(self, validated_data):
        return record_quality_metric(**validated_data)

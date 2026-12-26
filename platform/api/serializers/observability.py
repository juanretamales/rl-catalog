from rest_framework import serializers

from core.models import DataSourceHealthMetric


class DataSourceHealthMetricSerializer(serializers.ModelSerializer):
    """
    ES: Serializer de solo lectura para métricas diarias de salud operativa y frescura.
    EN: Read-only serializer for daily operational health and freshness metrics.
    """

    datasource_code = serializers.CharField(source="datasource.code", read_only=True)
    datasource_name = serializers.CharField(source="datasource.name", read_only=True)
    probe_node_code = serializers.CharField(
        source="probe_node.code",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = DataSourceHealthMetric
        fields = [
            "id",
            "datasource",
            "datasource_code",
            "datasource_name",
            "probe_node",
            "probe_node_code",
            "target_id",
            "metric_date",
            "uptime_percentage",
            "total_samples",
            "avg_latency_ms",
            "is_up",
            "freshness_status",
            "last_checked_at",
            "samples_summary",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

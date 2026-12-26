"""
Serializers para el endpoint de sincronización de esquemas desde RL Probe.
"""

from rest_framework import serializers

from core.models import DataSourceStructure


class SchemaSyncFieldSerializer(serializers.Serializer):
    """Representa una columna/campo introspeccionado por rl-probe."""

    name = serializers.CharField(max_length=255)
    type = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")
    native_type = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")
    data_type = serializers.CharField(max_length=50, required=False, allow_blank=True, default="")
    nullable = serializers.BooleanField(required=False, default=True)
    is_pk = serializers.BooleanField(required=False, default=False)
    is_fk = serializers.BooleanField(required=False, default=False)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    source_description = serializers.CharField(required=False, allow_blank=True, default="")
    display_name = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")
    default_value = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, default=None
    )
    referenced_table = serializers.CharField(
        max_length=255, required=False, allow_blank=True, default=""
    )
    referenced_column = serializers.CharField(
        max_length=255, required=False, allow_blank=True, default=""
    )

    def validate(self, attrs):
        resolved_type = (
            attrs.get("type")
            or attrs.get("native_type")
            or attrs.get("data_type")
            or ""
        )
        resolved_desc = attrs.get("description") or attrs.get("source_description") or ""
        attrs["type"] = resolved_type
        attrs["description"] = resolved_desc
        return attrs


def _validate_structure_kind(value: str) -> str:
    if value not in DataSourceStructure.Kind.values:
        raise serializers.ValidationError(
            f"Valor inválido '{value}'. Opciones permitidas: {', '.join(DataSourceStructure.Kind.values)}."
        )
    return value


class SchemaSyncStructurePayloadSerializer(serializers.Serializer):
    """Payload de sincronización para una estructura técnica (tabla/vista)."""

    structure_id = serializers.IntegerField(required=False, min_value=1)
    datasource_code = serializers.CharField(
        max_length=100, required=False, allow_blank=True, default=""
    )
    structure_name = serializers.CharField(
        max_length=255, required=False, allow_blank=True, default=""
    )
    structure_kind = serializers.CharField(
        max_length=20,
        required=False,
        default=DataSourceStructure.Kind.TABLE,
        validators=[_validate_structure_kind],
    )
    path = serializers.CharField(max_length=500, required=False, allow_blank=True, default="")
    row_count = serializers.IntegerField(required=False, allow_null=True, min_value=0, default=None)
    size_bytes = serializers.IntegerField(required=False, allow_null=True, min_value=0, default=None)
    is_dropped_in_source = serializers.BooleanField(required=False, default=False)
    fields = SchemaSyncFieldSerializer(many=True, required=False, default=list)

    def validate(self, attrs):
        has_id = attrs.get("structure_id") is not None
        has_ds_and_name = bool(attrs.get("datasource_code")) and bool(attrs.get("structure_name"))
        if not has_id and not has_ds_and_name:
            raise serializers.ValidationError(
                "Debe proporcionar 'structure_id' o el par ('datasource_code', 'structure_name')."
            )
        return attrs


class SchemaSyncRequestSerializer(serializers.Serializer):
    """
    Payload de entrada para `POST /api/probes/schema-sync/`.
    Soporta sincronización de una estructura individual o un lote en `structures`.
    """

    structure_id = serializers.IntegerField(required=False, min_value=1)
    datasource_code = serializers.CharField(
        max_length=100, required=False, allow_blank=True, default=""
    )
    structure_name = serializers.CharField(
        max_length=255, required=False, allow_blank=True, default=""
    )
    structure_kind = serializers.CharField(
        max_length=20,
        required=False,
        default=DataSourceStructure.Kind.TABLE,
        validators=[_validate_structure_kind],
    )
    path = serializers.CharField(max_length=500, required=False, allow_blank=True, default="")
    row_count = serializers.IntegerField(required=False, allow_null=True, min_value=0, default=None)
    size_bytes = serializers.IntegerField(required=False, allow_null=True, min_value=0, default=None)
    is_dropped_in_source = serializers.BooleanField(required=False, default=False)
    fields = SchemaSyncFieldSerializer(many=True, required=False, default=list)
    structures = SchemaSyncStructurePayloadSerializer(many=True, required=False)

    def validate(self, attrs):
        structures = attrs.get("structures")
        if structures is not None:
            if not structures:
                raise serializers.ValidationError(
                    {"structures": "La lista 'structures' no puede estar vacía."}
                )
            return attrs

        has_id = attrs.get("structure_id") is not None
        has_ds_and_name = bool(attrs.get("datasource_code")) and bool(attrs.get("structure_name"))
        if not has_id and not has_ds_and_name:
            raise serializers.ValidationError(
                "Debe proporcionar 'structure_id', el par ('datasource_code', 'structure_name'), "
                "o una lista no vacía en 'structures'."
            )
        return attrs


class SchemaSyncItemResponseSerializer(serializers.Serializer):
    """Resultado de reconciliación para una estructura."""

    structure_id = serializers.IntegerField()
    version = serializers.CharField(required=False)
    change_type = serializers.CharField(required=False)
    summary = serializers.CharField(required=False)
    snapshot_id = serializers.IntegerField()
    conflicts_created = serializers.IntegerField()
    added = serializers.IntegerField(required=False, default=0)
    missing = serializers.IntegerField(required=False, default=0)
    restored = serializers.IntegerField(required=False, default=0)
    modified = serializers.IntegerField(required=False, default=0)
    delta_rows = serializers.IntegerField(required=False, default=0)
    delta_bytes = serializers.IntegerField(required=False, default=0)
    status = serializers.CharField(required=False)


class SchemaSyncResponseSerializer(serializers.Serializer):
    """Respuesta de `POST /api/probes/schema-sync/`."""

    structure_id = serializers.IntegerField(required=False)
    version = serializers.CharField(required=False)
    change_type = serializers.CharField(required=False)
    summary = serializers.CharField(required=False)
    snapshot_id = serializers.IntegerField(required=False)
    conflicts_created = serializers.IntegerField(required=False)
    added = serializers.IntegerField(required=False)
    missing = serializers.IntegerField(required=False)
    restored = serializers.IntegerField(required=False)
    modified = serializers.IntegerField(required=False)
    delta_rows = serializers.IntegerField(required=False)
    delta_bytes = serializers.IntegerField(required=False)
    status = serializers.CharField(required=False)
    synced_count = serializers.IntegerField(required=False)
    results = SchemaSyncItemResponseSerializer(many=True, required=False)

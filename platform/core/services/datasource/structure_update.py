from django.db import transaction

from core.models import DataSourceField, DataSourceStructure

_EDITABLE_FIELDS = ("display_name", "description")


def _apply_curated_fields(instance, data: dict, user=None):
    """Aplica campos curados editables sin tocar nunca `source_description`."""
    for field_name in _EDITABLE_FIELDS:
        if field_name in data:
            setattr(instance, field_name, data[field_name])
    if user is not None and getattr(user, "is_authenticated", True):
        instance.updated_by = user
    instance.full_clean()
    instance.save()
    return instance


class UpdateDataSourceStructureService:
    """
    ES:
    Servicio de dominio para actualizar la documentación curada de una
    DataSourceStructure (`display_name`, `description`), preservando intacto
    `source_description` (comentario DDL original).

    EN:
    Domain service to update curated metadata of a DataSourceStructure
    without ever modifying `source_description`.
    """

    @staticmethod
    @transaction.atomic
    def execute(
        structure: DataSourceStructure,
        data: dict,
        user=None,
    ) -> DataSourceStructure:
        return _apply_curated_fields(structure, data, user=user)


class UpdateDataSourceFieldService:
    """
    ES:
    Servicio de dominio para actualizar la documentación curada de un
    DataSourceField (`display_name`, `description`), preservando intacto
    `source_description` (comentario DDL original).

    EN:
    Domain service to update curated metadata of a DataSourceField
    without ever modifying `source_description`.
    """

    @staticmethod
    @transaction.atomic
    def execute(
        field: DataSourceField,
        data: dict,
        user=None,
    ) -> DataSourceField:
        return _apply_curated_fields(field, data, user=user)

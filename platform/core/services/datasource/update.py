from django.db import transaction
from django.core.exceptions import ValidationError
from core.models import DataSource, Organization, DataDomain
from core.utils import sync_datasource_organizations, sync_datasource_domains
from typing import List, Optional, Any

_NOT_PROVIDED = object()

class UpdateDataSourceService:
    """
    Servicio de dominio para la actualización de un DataSource.
    Orquesta la actualización base, sincronización de M2M y validaciones.
    """
    
    @staticmethod
    @transaction.atomic
    def execute(
        datasource: DataSource,
        base_data: dict,
        organizations: Any = _NOT_PROVIDED,
        data_domains: Any = _NOT_PROVIDED,
        tags: Any = _NOT_PROVIDED
    ) -> DataSource:
        # 1. Asignar los campos base recibidos
        for field, value in base_data.items():
            setattr(datasource, field, value)

        # 2. Ejecutar la validación de modelo
        datasource.full_clean()

        # 3. Guardar la instancia base
        datasource.save()

        # 4. Sincronizar Organizaciones (M2M)
        if organizations is not _NOT_PROVIDED:
            sync_datasource_organizations(datasource, organizations)

        # 5. Sincronizar Dominios (M2M)
        if data_domains is not _NOT_PROVIDED:
            sync_datasource_domains(datasource, data_domains)

        # 6. Sincronizar Tags (M2M)
        if tags is not _NOT_PROVIDED:
            datasource.tags.set(tags)

        return datasource

from django.db import transaction
from core.models import DataSource, Organization, DataDomain, RLProbeNode, DataSourceProbeLink
from core.utils import sync_datasource_organizations, sync_datasource_domains
from core.utils.datasource_relation_utils import assign_initial_owner
from typing import List, Optional

class CreateDataSourceService:
    """
    Servicio de dominio para la creación de un DataSource.
    Orquesta la creación base, sincronización de M2M y la asignación del owner inicial.
    """
    
    @staticmethod
    @transaction.atomic
    def execute(
        creator,
        base_data: dict,
        organizations: Optional[List[Organization]] = None,
        domains: Optional[List[DataDomain]] = None,
        probe_node: Optional[RLProbeNode] = None,
        probe_target: Optional[str] = None
    ) -> DataSource:
        # 1. Crear la instancia base y validar
        datasource = DataSource(
            created_by=creator,
            **base_data
        )
        datasource.full_clean()
        datasource.save()

        # 2. Sincronizar Organizaciones (M2M)
        if organizations is not None:
            sync_datasource_organizations(datasource, organizations)

        # 3. Sincronizar Dominios (M2M)
        if domains is not None:
            sync_datasource_domains(datasource, domains)

        # 4. Gobernanza Inicial (Responsable técnico / Owner)
        assign_initial_owner(datasource, creator)

        # 5. Enlace con Probe (si se provee)
        if probe_node and probe_target:
            DataSourceProbeLink.objects.create(
                datasource=datasource,
                probe_node=probe_node,
                probe_target=probe_target,
                is_health_check_enabled=True
            )
            
            # 6. Auto-vinculación jerárquica
            from core.models import DataSourceRelation
            
            parts = probe_target.split('.')
            # Buscar el primer padre disponible
            for i in range(1, len(parts)):
                parent_target = '.'.join(parts[:-i])
                parent_link = DataSourceProbeLink.objects.filter(
                    probe_node=probe_node, 
                    probe_target=parent_target
                ).first()
                
                if parent_link:
                    DataSourceRelation.objects.get_or_create(
                        from_datasource=datasource,
                        to_datasource=parent_link.datasource,
                        relation_type=DataSourceRelation.RelationType.DEPENDS_ON,
                        defaults={
                            "created_by": creator,
                            "lineage_confidence": DataSourceRelation.LineageConfidence.AUTOMATED
                        }
                    )
                    break # Solo vincular al padre más directo
                    
            # Buscar hijos huérfanos que deberían depender de este nuevo padre
            child_links = DataSourceProbeLink.objects.filter(
                probe_node=probe_node,
                probe_target__startswith=f"{probe_target}."
            )
            
            for child_link in child_links:
                # Si el hijo tiene un padre intermedio (ej. yo soy DB, él es Tabla y el Esquema existe),
                # lo ideal sería no enlazarlo a la DB si ya está enlazado al Esquema, pero un get_or_create 
                # hacia nosotros está bien como fallback, o se podría hacer lógica más compleja.
                # Por ahora, simplemente enlazamos todos los descendientes que encontremos a este nuevo nodo
                # si no tenían el enlace, asegurando la continuidad del grafo.
                DataSourceRelation.objects.get_or_create(
                    from_datasource=child_link.datasource,
                    to_datasource=datasource,
                    relation_type=DataSourceRelation.RelationType.DEPENDS_ON,
                    defaults={
                        "created_by": creator,
                        "lineage_confidence": DataSourceRelation.LineageConfidence.AUTOMATED
                    }
                )

        return datasource

from django.db import transaction
from django.utils import timezone
import re
from typing import Dict, Any, Optional

from core.models import (
    DataSource,
    DataSourceType,
    DataSourceProbeLink,
    DataSourceRelation,
    DataSourceStructure,
    DataSourceField,
    RLProbeNode,
)
from core.utils.datasource_relation_utils import assign_initial_owner


def _slugify_code(text: str) -> str:
    """Genera un código limpio para DataSource."""
    clean = re.sub(r'[^a-zA-Z0-9_-]', '-', text).strip('-')
    return clean.upper()[:90]


class ImportProbeCatalogService:
    """
    ES:
    Servicio de dominio para importar catálogos completos descubiertos por RL Probe.
    Crea los DataSources correspondientes (base de datos, esquemas, tablas, vistas),
    sincroniza estructuras y campos con sus descripciones/help técnicas, infiere
    relaciones de linaje por Foreign Keys (si se solicita) y mantiene la trazabilidad
    de procedencia en DataSourceProbeLink.

    EN:
    Domain service to import full catalogs discovered by RL Probe.
    Creates corresponding DataSources, synchronizes structures and fields with
    technical descriptions/help, infers lineage relations from Foreign Keys
    (if requested), and tracks provenance in DataSourceProbeLink.
    """

    API_CONNECTORS = {"openapi", "rest", "api"}
    AI_CONNECTORS = {"mlflow", "ollama", "openai_compat", "mcp"}

    def __init__(
        self,
        probe_node: Optional[RLProbeNode] = None,
        target_name: Optional[str] = None,
        creator=None,
        connector: Optional[str] = None,
        import_lineage: bool = True,
        target_scope: Optional[str] = None,
    ):
        self.probe_node = probe_node
        self.target_name = target_name or ""
        self.creator = creator
        self.connector = (connector or "sql").lower()
        self.import_lineage = import_lineage
        self.target_scope = target_scope  # e.g., 'mysql-sakila.sakila'

    def import_catalog(
        self,
        node: RLProbeNode,
        target_name: str,
        catalog: Dict[str, Any],
        user,
        import_lineage: bool = True,
        target_scope: Optional[str] = None,
        connector: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Método de conveniencia para importar catálogo pasando los parámetros en una sola llamada."""
        self.probe_node = node
        self.target_name = target_name
        self.creator = user
        self.import_lineage = import_lineage
        self.target_scope = target_scope
        if connector:
            self.connector = connector.lower()
        elif self.connector in ("sql", ""):
            discovered_types = {
                (t_data.get("type") or "").upper()
                for db_data in (catalog or {}).values()
                for s_data in (db_data.get("schemas") or {}).values()
                for t_data in (s_data.get("tables") or {}).values()
            }
            if discovered_types & {"ENDPOINT", "RESOURCE"}:
                self.connector = "openapi"
            elif "TOOL" in discovered_types:
                self.connector = "mcp"
            elif "MODEL_VERSION" in discovered_types:
                self.connector = "mlflow"
        return self.execute(catalog)

    def _resolve_ds_type(self, node_kind: str) -> DataSourceType:
        """Resuelve el DataSourceType adecuado según el motor y tipo de nodo."""
        node_kind = node_kind.lower()
        conn = self.connector

        if conn in self.API_CONNECTORS:
            if node_kind == "database":
                root_code = "rest_service" if conn == "rest" else f"{conn}_api"
                candidates = [root_code, "rest_service", "openapi_api", conn, "openapi", "api"]
                default_code = root_code
                default_name = "REST Service" if conn == "rest" else f"{conn.upper()} API"
            else:
                specific_code = f"{conn}_{node_kind}"
                candidates = [specific_code, "rest_service", conn, "openapi", "api"]
                default_code = specific_code
                default_name = f"{conn.upper()} {node_kind.capitalize()}"

            existing = {
                obj.code: obj for obj in DataSourceType.objects.filter(code__in=candidates)
            }
            for code in candidates:
                if code in existing:
                    return existing[code]

            ds_type, _ = DataSourceType.objects.get_or_create(
                code=default_code,
                defaults={
                    "name": default_name,
                    "description": "Auto-generado para importación de Probe",
                },
            )
            return ds_type

        if conn in self.AI_CONNECTORS:
            if conn == "mcp" or node_kind == "tool":
                candidates = ["mcp_server", "ai"]
                default_code = "mcp_server"
                default_name = "Servidor MCP / Tools"
            elif node_kind == "collection":
                candidates = ["vector_store", "ai_volume", "ai_model", "ai"]
                default_code = "vector_store"
                default_name = "Vector Store"
            else:
                candidates = ["ai_model", "ai"]
                default_code = "ai_model"
                default_name = "Modelo de IA / LLM"

            existing = {
                obj.code: obj for obj in DataSourceType.objects.filter(code__in=candidates)
            }
            for code in candidates:
                if code in existing:
                    return existing[code]

            ds_type, _ = DataSourceType.objects.get_or_create(
                code=default_code,
                defaults={
                    "name": default_name,
                    "description": "Auto-generado para importación de Probe IA",
                },
            )
            return ds_type

        # Intentar match específico (ej. mysql_database, mysql_table)
        specific_code = f"{conn}_{node_kind}"
        ds_type = DataSourceType.objects.filter(code=specific_code).first()
        if ds_type:
            return ds_type

        # Intentar match por tipo de motor
        ds_type = DataSourceType.objects.filter(code=conn).first()
        if ds_type:
            return ds_type

        # Fallbacks estándar
        fallback_codes = ["DB", "POSTGRES", "FILE", "rest_service"]
        ds_type = DataSourceType.objects.filter(code__in=fallback_codes).first()
        if ds_type:
            return ds_type

        # Si aún no existe ningún DataSourceType en el sistema (por ejemplo en tests sin fixtures previos),
        # creamos un DataSourceType base para garantizar la integridad referencial.
        code_to_create = specific_code if specific_code else "DB"
        name_to_create = f"{conn.capitalize()} {node_kind.capitalize()}".strip() or "Database"
        ds_type, _ = DataSourceType.objects.get_or_create(
            code=code_to_create,
            defaults={"name": name_to_create, "description": "Auto-generado para importación de Probe"}
        )
        return ds_type

    @staticmethod
    def _resolve_table_kind(raw_type: str):
        """Mapea el tipo de objeto del catálogo a (node_kind, DataSourceStructure.Kind, etiqueta)."""
        normalized = (raw_type or "TABLE").upper()
        for keyword, result in (
            ("VIEW", ("view", DataSourceStructure.Kind.VIEW, "Vista")),
            ("ENDPOINT", ("endpoint", DataSourceStructure.Kind.ENDPOINT, "Endpoint")),
            ("RESOURCE", ("resource", DataSourceStructure.Kind.RESOURCE, "Recurso")),
            ("MODEL_VERSION", ("model_version", DataSourceStructure.Kind.MODEL_VERSION, "Versión de modelo")),
            ("TOOL", ("tool", DataSourceStructure.Kind.TOOL, "Herramienta")),
            ("COLLECTION", ("collection", DataSourceStructure.Kind.COLLECTION, "Colección")),
        ):
            if keyword in normalized:
                return result
        return ("table", DataSourceStructure.Kind.TABLE, "Tabla")

    def _map_field_data_type(self, raw_type: str) -> str:
        """Mapea tipos de datos SQL/NoSQL a las choices de DataSourceField."""
        t = (raw_type or "").upper()
        if any(k in t for k in ["INT", "SERIAL", "BIGINT", "SMALLINT", "TINYINT"]):
            return DataSourceField.DataType.INTEGER
        elif any(k in t for k in ["CHAR", "TEXT", "VARCHAR", "STRING", "UUID"]):
            return DataSourceField.DataType.STRING
        elif any(k in t for k in ["BOOL"]):
            return DataSourceField.DataType.BOOLEAN
        elif any(k in t for k in ["DATETIME", "TIMESTAMP", "TIME"]):
            return DataSourceField.DataType.DATETIME
        elif any(k in t for k in ["DATE"]):
            return DataSourceField.DataType.DATE
        elif any(k in t for k in ["FLOAT", "DOUBLE", "DECIMAL", "NUMERIC", "REAL"]):
            return DataSourceField.DataType.FLOAT
        elif any(k in t for k in ["JSON"]):
            return DataSourceField.DataType.JSON
        return DataSourceField.DataType.OTHER

    @transaction.atomic
    def execute(self, catalog_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ejecuta la importación del catálogo.
        Retorna estadísticas detalladas del proceso.
        """
        stats = {
            "datasources_created": 0,
            "datasources_updated": 0,
            "structures_synced": 0,
            "fields_synced": 0,
            "lineage_relations_created": 0,
            "orphaned_detected": 0,
        }

        now = timezone.now()
        active_paths = set()
        table_ds_map = {}  # (db, schema, table) -> DataSource
        container_ds_map = {}  # path -> DataSource

        # 1. Recorrer el árbol del catálogo para crear/actualizar DataSources
        for db_name, db_data in catalog_data.items():
            db_path = f"{self.target_name}.{db_name}"

            if self.target_scope and not (
                db_path.startswith(self.target_scope) or self.target_scope.startswith(db_path)
            ):
                continue

            active_paths.add(db_path)

            # DataSource Contenedor para la Base de Datos
            db_ds, db_created = self._get_or_create_datasource(
                source_path=db_path,
                name=f"{self.target_name} / {db_name}",
                node_kind="database",
                description=f"Base de datos {db_name} en target {self.target_name}",
                now=now,
            )
            container_ds_map[db_path] = db_ds
            if db_created:
                stats["datasources_created"] += 1
            else:
                stats["datasources_updated"] += 1

            schemas = db_data.get("schemas", {})
            for schema_name, schema_data in schemas.items():
                schema_path = f"{self.target_name}.{db_name}.{schema_name}"
                active_paths.add(schema_path)

                # Si el schema es diferente de la base de datos (ej. postgres public)
                schema_ds = db_ds
                if schema_name != db_name and schema_name != "public":
                    schema_ds, s_created = self._get_or_create_datasource(
                        source_path=schema_path,
                        name=f"{db_name}.{schema_name}",
                        node_kind="schema",
                        description=f"Esquema {schema_name} de {db_name}",
                        now=now,
                    )
                    container_ds_map[schema_path] = schema_ds
                    if s_created:
                        stats["datasources_created"] += 1
                    else:
                        stats["datasources_updated"] += 1

                    # Linaje jerárquico Schema -> Database
                    if self.import_lineage and schema_ds != db_ds:
                        _, rel_created = DataSourceRelation.objects.get_or_create(
                            from_datasource=schema_ds,
                            to_datasource=db_ds,
                            relation_type=DataSourceRelation.RelationType.DEPENDS_ON,
                            defaults={
                                "lineage_type": DataSourceRelation.LineageType.DEPENDS_ON,
                                "lineage_confidence": DataSourceRelation.LineageConfidence.AUTOMATED,
                                "created_by": self.creator,
                            },
                        )
                        if rel_created:
                            stats["lineage_relations_created"] += 1

                # Tablas y Vistas
                tables = schema_data.get("tables", {})
                for table_name, table_data in tables.items():
                    table_path = f"{self.target_name}.{db_name}.{schema_name}.{table_name}"
                    if self.target_scope and not table_path.startswith(self.target_scope):
                        continue

                    active_paths.add(table_path)
                    raw_type = (table_data.get("type") or "TABLE").upper()
                    node_kind, struct_kind, kind_label = self._resolve_table_kind(raw_type)
                    table_desc = table_data.get("description") or f"{kind_label} {table_name}"

                    table_ds, t_created = self._get_or_create_datasource(
                        source_path=table_path,
                        name=table_name,
                        node_kind=node_kind,
                        description=table_desc,
                        now=now,
                    )
                    table_ds_map[(db_name, schema_name, table_name)] = table_ds
                    # Atajo por solo nombre de tabla si no hay colisiones en el mismo db
                    table_ds_map[(db_name, table_name)] = table_ds

                    if t_created:
                        stats["datasources_created"] += 1
                    else:
                        stats["datasources_updated"] += 1

                    # Linaje jerárquico Tabla -> Contenedor (Schema o DB)
                    if self.import_lineage:
                        _, h_created = DataSourceRelation.objects.get_or_create(
                            from_datasource=table_ds,
                            to_datasource=schema_ds,
                            relation_type=DataSourceRelation.RelationType.DEPENDS_ON,
                            defaults={
                                "lineage_type": DataSourceRelation.LineageType.DEPENDS_ON,
                                "lineage_confidence": DataSourceRelation.LineageConfidence.AUTOMATED,
                                "created_by": self.creator,
                            },
                        )
                        if h_created:
                            stats["lineage_relations_created"] += 1

                    # 2. Sincronizar Estructura y Reconciliación Inteligente con Preservación de Gobernanza
                    struct_meta = {}
                    if "row_count" in table_data:
                        struct_meta["row_count"] = table_data["row_count"]
                    if "size_bytes" in table_data:
                        struct_meta["size_bytes"] = table_data["size_bytes"]

                    raw_table_desc = (table_data.get("description") or "").strip()
                    structure, _ = DataSourceStructure.objects.update_or_create(
                        datasource=table_ds,
                        name=table_name,
                        kind=struct_kind,
                        defaults={
                            "display_name": table_name,
                            "path": table_path,
                            "source_description": raw_table_desc,
                            "metadata": struct_meta,
                            "status": DataSourceStructure.Status.ACTIVE,
                            "updated_by": self.creator,
                        },
                    )
                    stats["structures_synced"] += 1

                    # Reconciliación Inteligente de Campos, SemVer, Deltas de Volumetría y Conflictos
                    from core.services.schema import SchemaReconciliationService

                    fields = table_data.get("fields", [])
                    row_count = table_data.get("row_count")
                    size_bytes = table_data.get("size_bytes")

                    SchemaReconciliationService.reconcile(
                        structure=structure,
                        incoming_fields=fields,
                        incoming_row_count=row_count,
                        incoming_size_bytes=size_bytes,
                        probe_node=self.probe_node,
                    )
                    stats["fields_synced"] += len(fields)

        # 3. Inferencia de Linaje basada en Foreign Keys entre tablas
        if self.import_lineage:
            for db_name, db_data in catalog_data.items():
                for schema_name, schema_data in db_data.get("schemas", {}).items():
                    for table_name, table_data in schema_data.get("tables", {}).items():
                        source_ds = table_ds_map.get((db_name, schema_name, table_name))
                        if not source_ds:
                            continue

                        for f in table_data.get("fields", []):
                            if f.get("is_fk") and f.get("referenced_table"):
                                ref_table = f["referenced_table"]
                                # Buscar destino en el mismo esquema o en la misma base de datos
                                target_ds = table_ds_map.get(
                                    (db_name, schema_name, ref_table)
                                ) or table_ds_map.get((db_name, ref_table))

                                if target_ds and target_ds != source_ds:
                                    _, rel_created = DataSourceRelation.objects.get_or_create(
                                        from_datasource=source_ds,
                                        to_datasource=target_ds,
                                        relation_type=DataSourceRelation.RelationType.DEPENDS_ON,
                                        defaults={
                                            "lineage_type": DataSourceRelation.LineageType.DEPENDS_ON,
                                            "lineage_confidence": DataSourceRelation.LineageConfidence.AUTOMATED,
                                            "created_by": self.creator,
                                        },
                                    )
                                    if rel_created:
                                        stats["lineage_relations_created"] += 1

        # 4. Trazabilidad: Detección de activos eliminados en la fuente (Orphaned)
        prefix = f"{self.target_name}."
        if self.target_scope:
            prefix = self.target_scope

        existing_links = DataSourceProbeLink.objects.filter(
            probe_node=self.probe_node,
            source_path__startswith=prefix,
        )

        for link in existing_links:
            if link.source_path and link.source_path not in active_paths:
                if link.sync_status != DataSourceProbeLink.SyncStatus.ORPHANED_IN_SOURCE:
                    link.sync_status = DataSourceProbeLink.SyncStatus.ORPHANED_IN_SOURCE
                    link.save(update_fields=["sync_status", "updated_at"])
                    stats["orphaned_detected"] += 1

        return stats

    def _get_or_create_datasource(
        self, source_path: str, name: str, node_kind: str, description: str, now
    ):
        """Busca si el DataSource ya existe por su enlace de probe, o lo crea de cero."""
        link = DataSourceProbeLink.objects.filter(
            probe_node=self.probe_node, source_path=source_path
        ).select_related("datasource").first()

        if link:
            ds = link.datasource
            # Actualizar timestamps y reactivar si estaba marcado como huérfano
            link.sync_status = DataSourceProbeLink.SyncStatus.ACTIVE
            link.last_synced_at = now
            link.save(update_fields=["sync_status", "last_synced_at", "updated_at"])

            if not ds.description and description:
                ds.description = description
                ds.save(update_fields=["description"])
            return ds, False

        # Crear nuevo DataSource
        code_base = f"DS-{_slugify_code(source_path)}"
        unique_code = code_base
        counter = 1
        while DataSource.objects.filter(code=unique_code).exists():
            unique_code = f"{code_base[:80]}-{counter}"
            counter += 1

        ds_type = self._resolve_ds_type(node_kind)

        ds = DataSource.objects.create(
            code=unique_code,
            name=name,
            description=description,
            data_source_type=ds_type,
            status=DataSource.Status.PUBLISHED,
            created_by=self.creator,
        )

        assign_initial_owner(ds, self.creator)

        DataSourceProbeLink.objects.create(
            datasource=ds,
            probe_node=self.probe_node,
            probe_target=self.target_name,
            source_path=source_path,
            source_type=node_kind.upper(),
            is_health_check_enabled=True,
            sync_status=DataSourceProbeLink.SyncStatus.ACTIVE,
            last_synced_at=now,
        )

        return ds, True

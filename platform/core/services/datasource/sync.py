from django.db import transaction
from core.models import DataSource, DataSourceStructure, DataSourceField

class SyncDataSourceMetadataService:
    """
    ES: 
    Servicio para sincronizar los metadatos de un DataSource usando 
    el payload enviado por el RL Catalog Sync Worker.
    
    EN:
    Service to synchronize DataSource metadata using the payload
    sent by the RL Catalog Sync Worker.
    """

    def __init__(self, datasource: DataSource, user=None):
        self.datasource = datasource
        self.user = user

    @staticmethod
    def _resolve_structure_kind(table_type: str) -> str:
        """Mapea el tipo de objeto recibido desde el worker/probe a DataSourceStructure.Kind."""
        normalized = (table_type or "TABLE").upper()
        for keyword, kind in (
            ("VIEW", DataSourceStructure.Kind.VIEW),
            ("ENDPOINT", DataSourceStructure.Kind.ENDPOINT),
            ("RESOURCE", DataSourceStructure.Kind.RESOURCE),
        ):
            if keyword in normalized:
                return kind
        return DataSourceStructure.Kind.TABLE

    @transaction.atomic
    def sync_catalog(self, catalog_data: dict) -> dict:
        """
        Recibe el diccionario 'catalog' (mapa de bases de datos)
        y hace upsert de esquemas, tablas y campos.
        
        Retorna estadísticas de la operación.
        """
        stats = {
            "schemas_created": 0,
            "schemas_updated": 0,
            "tables_created": 0,
            "tables_updated": 0,
            "fields_created": 0,
            "fields_updated": 0,
        }

        for db_name, db_data in catalog_data.items():
            schemas = db_data.get("schemas", {})
            for schema_name, schema_data in schemas.items():
                # Upsert Schema
                schema_struct, created = DataSourceStructure.objects.update_or_create(
                    datasource=self.datasource,
                    parent=None,
                    name=schema_name,
                    kind=DataSourceStructure.Kind.SCHEMA,
                    defaults={
                        "display_name": schema_name,
                        "path": f"{db_name}.{schema_name}",
                        "source_description": (schema_data.get("description") or "").strip(),
                        "status": DataSourceStructure.Status.ACTIVE,
                        "updated_by": self.user,
                    }
                )
                if created:
                    if self.user and not schema_struct.created_by:
                        schema_struct.created_by = self.user
                        schema_struct.save(update_fields=["created_by"])
                    stats["schemas_created"] += 1
                else:
                    stats["schemas_updated"] += 1

                # Upsert Tables
                tables = schema_data.get("tables", {})
                for table_name, table_data in tables.items():
                    table_type = table_data.get("type", "TABLE")
                    kind = self._resolve_structure_kind(table_type)
                    
                    table_meta = {}
                    if "row_count" in table_data:
                        table_meta["row_count"] = table_data["row_count"]
                    if "size_bytes" in table_data:
                        table_meta["size_bytes"] = table_data["size_bytes"]

                    table_struct, t_created = DataSourceStructure.objects.update_or_create(
                        datasource=self.datasource,
                        parent=schema_struct,
                        name=table_name,
                        kind=kind,
                        defaults={
                            "display_name": table_name,
                            "path": f"{db_name}.{schema_name}.{table_name}",
                            "source_description": (table_data.get("description") or "").strip(),
                            "metadata": table_meta,
                            "status": DataSourceStructure.Status.ACTIVE,
                            "updated_by": self.user,
                        }
                    )
                    if t_created:
                        if self.user and not table_struct.created_by:
                            table_struct.created_by = self.user
                            table_struct.save(update_fields=["created_by"])
                        stats["tables_created"] += 1
                    else:
                        stats["tables_updated"] += 1

                    # Upsert Fields
                    fields = table_data.get("fields", [])
                    sort_order = 0
                    for field_data in fields:
                        sort_order += 10
                        
                        f_name = field_data.get("name")
                        f_type = field_data.get("type", "")
                        
                        # Mapeo simple de tipos (se puede mejorar)
                        f_type_upper = f_type.upper()
                        if "INT" in f_type_upper or "SERIAL" in f_type_upper:
                            data_type = DataSourceField.DataType.INTEGER
                        elif "CHAR" in f_type_upper or "TEXT" in f_type_upper or "UUID" in f_type_upper:
                            data_type = DataSourceField.DataType.STRING
                        elif "BOOL" in f_type_upper:
                            data_type = DataSourceField.DataType.BOOLEAN
                        elif "DATE" in f_type_upper or "TIME" in f_type_upper:
                            data_type = DataSourceField.DataType.DATETIME
                        elif "FLOAT" in f_type_upper or "DOUBLE" in f_type_upper or "NUMERIC" in f_type_upper or "REAL" in f_type_upper:
                            data_type = DataSourceField.DataType.FLOAT
                        elif "JSON" in f_type_upper:
                            data_type = DataSourceField.DataType.JSON
                        else:
                            data_type = DataSourceField.DataType.OTHER

                        field_meta = {
                            "original_type": f_type
                        }
                        if field_data.get("default_value") is not None:
                            field_meta["default_value"] = field_data.get("default_value")
                        if field_data.get("referenced_table"):
                            field_meta["referenced_table"] = field_data.get("referenced_table")
                        if field_data.get("referenced_column"):
                            field_meta["referenced_column"] = field_data.get("referenced_column")

                        field_obj, f_created = DataSourceField.objects.update_or_create(
                            structure=table_struct,
                            name=f_name,
                            defaults={
                                "display_name": f_name,
                                "data_type": data_type,
                                "source_description": (field_data.get("description") or "").strip(),
                                "is_nullable": field_data.get("nullable", True),
                                "is_primary_key": field_data.get("is_pk", False),
                                "is_foreign_key": field_data.get("is_fk", False),
                                "sort_order": sort_order,
                                "metadata": field_meta,
                                "status": DataSourceField.Status.ACTIVE,
                                "updated_by": self.user,
                            }
                        )
                        if f_created:
                            if self.user and not field_obj.created_by:
                                field_obj.created_by = self.user
                                field_obj.save(update_fields=["created_by"])
                            stats["fields_created"] += 1
                        else:
                            stats["fields_updated"] += 1

        # NOTA: Opcionalmente podríamos marcar como DELETED aquellas 
        # estructuras que ya no están en el nuevo payload. 
        # Por simplicidad en V1, dejaremos solo Upserts.

        return stats

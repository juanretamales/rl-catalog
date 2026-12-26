"""
Capa abstracta intermedia para DataSource Handlers de motores de bases de datos (V1).
Centraliza el esquema lógico común (metadata_version, database_name, schema_default),
capacidades declarativas y protección de claves sensibles sin acoplar red ni infraestructura.
"""

from .base import BaseDataSourceHandler


class DatabaseDataSourceHandler(BaseDataSourceHandler):
    """
    Handler base intermedio para motores de bases de datos (SQL, NoSQL, Data Warehouses).
    Las subclases concretas deben sobrescribir `get_type_codes()` y ajustar los atributos
    declarativos (`supports_schemas`, `requires_schema_default`, `default_schema_name`).
    """

    supports_schemas: bool = True
    requires_schema_default: bool = False
    default_schema_name: str = ""

    def get_extra_schema_properties(self) -> dict:
        """Hook para que subclases declaren propiedades adicionales en el JSON Schema."""
        return {}

    def get_extra_required_keys(self) -> list[str]:
        """Hook para que subclases declaren claves requeridas adicionales."""
        return []

    def get_metadata_schema(self) -> dict:
        """Construye el JSON Schema estricto compartido para motores de bases de datos."""
        properties: dict = {
            "metadata_version": {"type": "integer"},
            "database_name": {"type": "string", "minLength": 1},
        }
        required: list[str] = ["metadata_version", "database_name"]

        if self.supports_schemas:
            properties["schema_default"] = {"type": "string"}
            if self.requires_schema_default:
                required.append("schema_default")

        properties.update(self.get_extra_schema_properties())
        for key in self.get_extra_required_keys():
            if key not in required:
                required.append(key)

        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": properties,
            "required": required,
            "additionalProperties": False,
        }

    def get_default_metadata(self) -> dict:
        """Retorna la metadata inicial para un DataSource de base de datos."""
        defaults: dict = {
            "metadata_version": 1,
            "database_name": "",
        }
        if self.supports_schemas:
            defaults["schema_default"] = self.default_schema_name
        return defaults

    def get_sensitive_metadata_keys(self) -> list[str]:
        """Claves de infraestructura o credenciales que nunca deben exponerse en metadata."""
        return ["password", "secret", "token", "api_key", "connection_string"]

    def get_capabilities(self) -> dict:
        """Capacidades declarativas V1 soportadas por motores de bases de datos."""
        return {
            "supports_structures": True,
            "supports_fields": True,
            "supports_relations": True,
            "supports_schemas": self.supports_schemas,
        }

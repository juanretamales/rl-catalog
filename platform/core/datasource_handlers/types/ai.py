from ..base import BaseDataSourceHandler


class AIDataSourceHandler(BaseDataSourceHandler):
    """
    Handler base para activos de Inteligencia Artificial en V1.
    Valida estrictamente metadata lógica (sin secretos ni URLs de conexión).
    """

    def get_sensitive_metadata_keys(self) -> list[str]:
        return ["api_key", "secret", "token", "password", "credentials"]

    def get_metadata_schema(self) -> dict:
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "metadata_version": {"type": "integer"},
                "model_family": {"type": "string"},
                "modality": {"type": "string"},
                "license": {"type": "string"},
            },
            "required": ["metadata_version"],
            "additionalProperties": False,
        }

    def get_default_metadata(self) -> dict:
        return {
            "metadata_version": 1,
        }


class AIModelDataSourceHandler(AIDataSourceHandler):
    """Handler para modelos ML / LLM registrados (`ai_model`)."""

    @classmethod
    def get_type_codes(cls) -> list[str]:
        return ["ai_model"]

    def get_metadata_schema(self) -> dict:
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "metadata_version": {"type": "integer"},
                "model_family": {"type": "string"},
                "parameter_count": {"type": "string"},
                "context_window": {"type": "integer"},
                "modality": {"type": "string"},
                "license": {"type": "string"},
                "deployment_mode": {"type": "string"},
            },
            "required": ["metadata_version"],
            "additionalProperties": False,
        }

    def get_default_metadata(self) -> dict:
        return {
            "metadata_version": 1,
            "model_family": "",
            "modality": "text",
        }


class AIVolumeDataSourceHandler(AIDataSourceHandler):
    """Handler para volúmenes / corpus documentales de IA (`ai_volume`)."""

    @classmethod
    def get_type_codes(cls) -> list[str]:
        return ["ai_volume"]

    def get_metadata_schema(self) -> dict:
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "metadata_version": {"type": "integer"},
                "format": {"type": "string"},
                "document_count": {"type": "integer"},
                "language": {"type": "string"},
                "license": {"type": "string"},
            },
            "required": ["metadata_version"],
            "additionalProperties": False,
        }

    def get_default_metadata(self) -> dict:
        return {
            "metadata_version": 1,
            "format": "",
        }


class VectorStoreDataSourceHandler(AIDataSourceHandler):
    """Handler para bases e índices vectoriales (`vector_store`)."""

    @classmethod
    def get_type_codes(cls) -> list[str]:
        return ["vector_store"]

    def get_metadata_schema(self) -> dict:
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "metadata_version": {"type": "integer"},
                "embedding_model": {"type": "string"},
                "dimensions": {"type": "integer"},
                "distance_metric": {"type": "string"},
                "index_type": {"type": "string"},
            },
            "required": ["metadata_version"],
            "additionalProperties": False,
        }

    def get_default_metadata(self) -> dict:
        return {
            "metadata_version": 1,
            "distance_metric": "cosine",
        }


class FeatureStoreDataSourceHandler(AIDataSourceHandler):
    """Handler para Feature Stores ML (`feature_store`)."""

    @classmethod
    def get_type_codes(cls) -> list[str]:
        return ["feature_store"]

    def get_metadata_schema(self) -> dict:
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "metadata_version": {"type": "integer"},
                "entity_key": {"type": "string"},
                "ttl_seconds": {"type": "integer"},
                "serving_mode": {"type": "string"},
            },
            "required": ["metadata_version"],
            "additionalProperties": False,
        }

    def get_default_metadata(self) -> dict:
        return {
            "metadata_version": 1,
            "serving_mode": "offline",
        }


class MCPServerDataSourceHandler(AIDataSourceHandler):
    """Handler para servidores MCP y catálogos de tools (`mcp_server`)."""

    @classmethod
    def get_type_codes(cls) -> list[str]:
        return ["mcp_server"]

    def get_metadata_schema(self) -> dict:
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "metadata_version": {"type": "integer"},
                "transport": {"type": "string"},
                "protocol_version": {"type": "string"},
                "capabilities": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
            "required": ["metadata_version"],
            "additionalProperties": False,
        }

    def get_default_metadata(self) -> dict:
        return {
            "metadata_version": 1,
            "transport": "stdio",
        }

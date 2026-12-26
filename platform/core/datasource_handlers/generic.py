from .base import BaseDataSourceHandler

class GenericDataSourceHandler(BaseDataSourceHandler):
    """
    Handler genérico de fallback para DataSourceTypes que no tienen
    una implementación técnica registrada. Evita que el sistema colapse.
    Proporciona un esquema de metadata vacío y seguro.
    """

    @classmethod
    def get_type_codes(cls) -> list[str]:
        # El genérico no se registra para un tipo específico, es un fallback.
        return []

    def get_metadata_schema(self) -> dict:
        """
        Esquema cerrado: No permite ninguna propiedad.
        Garantiza que no se inyecte basura si no hay handler para procesarla.
        """
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "metadata_version": {"type": "integer"}
            },
            "additionalProperties": False,
            "required": ["metadata_version"]
        }

    def get_default_metadata(self) -> dict:
        return {"metadata_version": 1}

    def normalize_metadata(self, metadata: dict) -> dict:
        """
        Normaliza la metadata antes de cualquier validación.

        Este método es responsable de:

        - agregar valores por defecto;
        - migrar versiones antiguas;
        - completar metadata requerida;
        - mantener compatibilidad hacia atrás.

        La validación mediante JSON Schema siempre debe ejecutarse
        después de esta etapa.
        """
        normalized = dict(metadata or {})
        normalized.setdefault("metadata_version", 1)
        return normalized

    def get_sensitive_metadata_keys(self) -> list[str]:
        # Genérico no guarda secretos
        return []

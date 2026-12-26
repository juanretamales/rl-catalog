"""
Contrato base para DataSource Handlers (V1).
Define operaciones declarativas, pasivas y estrictas para metadata.
"""

class BaseDataSourceHandler:
    @classmethod
    def get_type_codes(cls) -> list[str]:
        """
        Devuelve los códigos de DataSourceType soportados.
        Debe ser sobrescrito por las subclases.
        """
        return []

    def get_metadata_schema(self) -> dict:
        """
        Devuelve el JSON Schema estricto para validar DataSource.metadata.
        En V1 se requiere explicitamente {"additionalProperties": False}.
        """
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {},
            "additionalProperties": False
        }

    def get_default_metadata(self) -> dict:
        """
        Devuelve la estructura por defecto al inicializar un nuevo DataSource de este tipo.
        """
        return {}

    def validate_metadata(self, metadata: dict) -> dict:
        """
        Valida metadata contra el esquema utilizando jsonschema.
        Si la metadata es inválida, lanza MetadataValidationError.
        Retorna la metadata validada.
        """
        if not isinstance(metadata, dict):
            from .exceptions import MetadataValidationError
            raise MetadataValidationError("Metadata debe ser un diccionario JSON válido.")
            
        import jsonschema
        from jsonschema.exceptions import ValidationError
        from .exceptions import MetadataValidationError
        
        schema = self.get_metadata_schema()
        try:
            jsonschema.validate(
                instance=metadata, 
                schema=schema, 
                format_checker=jsonschema.FormatChecker()
            )
        except ValidationError as e:
            raise MetadataValidationError(f"Error de validación de metadata: {e.message}")
            
        return metadata

    def normalize_metadata(self, metadata: dict) -> dict:
        """
        Aplica migraciones o conversiones sobre la metadata recibida para adaptarla a la versión actual.
        Retorna el diccionario actualizado.
        """
        # Se asume que la metadata en bruto sin versión es la V1.
        if "metadata_version" not in metadata:
            metadata["metadata_version"] = 1
        return metadata

    def get_display_metadata(self, metadata: dict) -> dict:
        """
        Filtra la metadata para asegurar que ninguna clave sensible llegue a la UI o API pública.
        """
        sensitive = self.get_sensitive_metadata_keys()
        return {k: v for k, v in metadata.items() if k not in sensitive}

    def get_sensitive_metadata_keys(self) -> list[str]:
        """
        Define las claves que nunca deben ser expuestas.
        """
        return []

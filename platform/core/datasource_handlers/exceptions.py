"""
Excepciones específicas para DataSource Handlers.
Pertenece a core para mantener separación de dominio.
"""

class DataSourceHandlerError(Exception):
    """Excepción base para todos los errores de handlers de DataSource."""
    pass

class MetadataValidationError(DataSourceHandlerError):
    """Lanzada cuando la validación de metadata falla contra el JSON Schema u otras reglas."""
    pass

class HandlerNotRegisteredError(DataSourceHandlerError):
    """Lanzada cuando se intenta obtener un handler específico no registrado (aunque el fallback suele evitarla)."""
    pass

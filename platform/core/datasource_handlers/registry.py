from .base import BaseDataSourceHandler
from .generic import GenericDataSourceHandler

class DataSourceHandlerRegistry:
    """
    Registry singleton para gestionar los handlers de DataSource.
    Resuelve el handler apropiado según el código del DataSourceType.
    """
    _handlers: dict[str, BaseDataSourceHandler] = {}
    _generic_handler = GenericDataSourceHandler()

    @classmethod
    def register(cls, handler_class: type[BaseDataSourceHandler]):
        """
        Instancia y registra un handler para todos los códigos de tipo que soporte.
        """
        handler_instance = handler_class()
        for type_code in handler_class.get_type_codes():
            cls._handlers[type_code] = handler_instance

    @classmethod
    def get_handler(cls, type_code: str) -> BaseDataSourceHandler:
        """
        Retorna el handler registrado para el código dado.
        Si no existe, devuelve siempre el GenericDataSourceHandler para evitar fallos.
        """
        if not type_code:
            return cls._generic_handler
            
        return cls._handlers.get(type_code, cls._generic_handler)

    @classmethod
    def get_all_registered_types(cls) -> list[str]:
        return list(cls._handlers.keys())

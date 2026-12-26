from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        # Asegura la carga del registry y sus handlers durante la inicialización
        from . import datasource_handlers
        from core.plugins import PluginRegistry

        PluginRegistry.load_from_settings()

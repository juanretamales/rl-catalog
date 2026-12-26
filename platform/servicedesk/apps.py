from django.apps import AppConfig
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

class ServicedeskConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'servicedesk'

    def ready(self):
        layout_mode = getattr(settings, 'SERVICEDESK_LAYOUT_MODE', 'integrated')
        if layout_mode == 'standalone':
            raise ImproperlyConfigured("ServiceDesk standalone layout mode is planned but not implemented yet.")
        elif layout_mode != 'integrated':
            raise ImproperlyConfigured(f"Invalid SERVICEDESK_LAYOUT_MODE '{layout_mode}'. Supported values: 'integrated'.")

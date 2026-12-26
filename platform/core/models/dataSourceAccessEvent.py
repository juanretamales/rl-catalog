from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

class DataSourceAccessEvent(models.Model):
    """
    ES:
    Registro de acceso efectivo a un DataSource.

    Este modelo representa el uso real del activo de datos, independiente
    de cómo se obtuvo el permiso.

    Se utiliza para auditoría operativa y monitoreo de uso.

    Responde a:
        👉 ¿Quién accedió al DataSource, cómo y cuándo?

    EN:
    Represents an actual access event to a DataSource.
    """

    class Action(models.TextChoices):
        VIEW = "VIEW", "Visualización"
        DOWNLOAD = "DOWNLOAD", "Descarga"
        EDIT = "EDIT", "Edición"
        DELETE = "DELETE", "Eliminación"
        ADMIN = "ADMIN", "Administración"
        SEARCH = "SEARCH", "Búsqueda"
        API_CALL = "API_CALL", "Llamada API"

    class Result(models.TextChoices):
        SUCCESS = "SUCCESS", "Exitoso"
        DENIED = "DENIED", "Denegado"
        ERROR = "ERROR", "Error"

    datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="access_events",
        help_text="DataSource accedido."
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="datasource_access_events",
        help_text="Usuario que realizó el acceso."
    )

    action = models.CharField(
        max_length=20,
        choices=Action.choices,
        help_text="Tipo de acción realizada sobre el DataSource."
    )

    result = models.CharField(
        max_length=20,
        choices=Result.choices,
        default=Result.SUCCESS,
        help_text="Resultado del intento de acceso."
    )

    timestamp = models.DateTimeField(default=timezone.now)

    # Contexto técnico (opcional pero muy útil)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    # Relación opcional al grant usado
    permission_grant = models.ForeignKey(
        "core.DataSourcePermissionGrant",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="access_events",
        help_text="Grant utilizado para autorizar el acceso (si aplica)."
    )

    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text="Información adicional del evento (ej: endpoint, payload, etc.)"
    )

    class Meta:
        indexes = [
            models.Index(fields=["datasource", "timestamp"]),
            models.Index(fields=["user", "timestamp"]),
            models.Index(fields=["action"]),
            models.Index(fields=["result"]),
        ]

    def __str__(self):
        return f"{self.datasource} - {self.action} - {self.timestamp}"

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - eventos reales de acceso a un DataSource
        - uso efectivo del activo de datos
        - auditoría operativa del sistema

    ✔ Se usa para:
        - registrar quién accede a qué datos
        - detectar accesos indebidos o fallidos
        - analizar patrones de uso
        - cumplir requerimientos de auditoría y compliance
        - monitorear actividad en datos sensibles

    ✔ Diferencia conceptual:

        DataSourcePermissionGrant = autorización (permiso)
        DataSourcePermissionEvent = cambios del permiso
        DataSourceAccessEvent = uso real del dato

    ✔ Este modelo NO representa:
        - permisos
        - cambios administrativos
        - responsabilidad sobre el dato

        Solo representa acceso (intento o ejecución).

    ✔ Ejemplo:

        Usuario: jperez
        DataSource: "Base Clientes CRM"
        Acción: VIEW
        Resultado: SUCCESS
        Timestamp: 2026-04-17 10:32

        → indica que el usuario accedió exitosamente al activo

    ✔ Relación con permisos:

        - Un acceso puede estar asociado a un PermissionGrant
        - Pero también puede no estarlo (ej: acceso público o fallback por VisibilityLevel)

    ✔ Campo result:

        SUCCESS → acceso permitido y ejecutado
        DENIED  → acceso bloqueado por reglas de seguridad
        ERROR   → fallo técnico al intentar acceder

    ✔ Campo metadata:

        Permite almacenar contexto adicional, por ejemplo:
            - endpoint consumido
            - parámetros de consulta
            - tipo de archivo descargado
            - acción específica dentro de la UI

    ✔ Nota sobre user:

        Puede ser null en escenarios como:
            - accesos anónimos (si existen)
            - procesos automatizados sin usuario explícito

    ✔ Nota sobre ip_address y user_agent:

        Permiten trazabilidad técnica adicional útil para:
            - auditoría de seguridad
            - análisis forense
            - detección de patrones sospechosos

    ✔ Buenas prácticas:

        - este modelo debe ser append-only (no editar registros históricos)
        - evitar borrar registros salvo políticas de retención
        - indexar bien para consultas por auditoría

    ✔ Posibles mejoras futuras:
        - session_id para agrupar eventos
        - correlación con logs externos (ej: request_id)
        - integración con herramientas de seguridad (SIEM)
        - geolocalización basada en IP
        - clasificación de sensibilidad del evento

    =========================
    """
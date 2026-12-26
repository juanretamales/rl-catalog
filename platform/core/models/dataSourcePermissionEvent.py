from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

class DataSourcePermissionEvent(models.Model):
    """
    ES:
    Registro histórico de eventos administrativos sobre un DataSourcePermissionGrant.

    Este modelo actúa como un event log que permite reconstruir la evolución
    de un permiso en el tiempo.

    No reemplaza el estado actual del grant, sino que lo complementa.

    Responde a:
        👉 ¿Qué cambios ocurrieron sobre este permiso?
    """

    class EventType(models.TextChoices):
        GRANT = "GRANT", "Otorgado"
        CHANGE = "CHANGE", "Modificado"
        DISABLE = "DISABLE", "Deshabilitado"
        ENABLE = "ENABLE", "Habilitado"
        REVOKE = "REVOKE", "Revocado"
        EXPIRE = "EXPIRE", "Expirado"
        DELETE = "DELETE", "Eliminado"
        RESTORE = "RESTORE", "Restaurado"
        NOTE = "NOTE", "Nota"

    grant = models.ForeignKey(
        "core.DataSourcePermissionGrant",
        on_delete=models.CASCADE,
        related_name="events",
        help_text="Grant al que pertenece este evento."
    )

    event_type = models.CharField(
        max_length=16,
        choices=EventType.choices,
        help_text="Tipo de evento ocurrido sobre el permiso."
    )

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="datasource_permission_events",
        help_text="Usuario que ejecutó la acción."
    )

    timestamp = models.DateTimeField(default=timezone.now)

    # Snapshot parcial
    prev_status = models.CharField(max_length=16, blank=True)
    new_status = models.CharField(max_length=16, blank=True)

    prev_valid_until = models.DateTimeField(null=True, blank=True)
    new_valid_until = models.DateTimeField(null=True, blank=True)

    reason = models.TextField(blank=True)

    evidence_attachment = models.ForeignKey(
        "core.DataSourceAttachment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="permission_events_evidence"
    )

    class Meta:
        indexes = [
            models.Index(fields=["timestamp"]),
            models.Index(fields=["event_type"]),
            models.Index(fields=["grant"]),
        ]

    def __str__(self):
        return f"{self.grant} - {self.event_type} - {self.timestamp}"
from django.conf import settings
from django.db import models

class UserOrganizationMembershipEvent(models.Model):
    """
    ES:
    Historial append-only de eventos ocurridos sobre una membresía organizacional.
    """
    class Action(models.TextChoices):
        CREATED = "CREATED", "Created"
        UPDATED = "UPDATED", "Updated"
        ACTIVATED = "ACTIVATED", "Activated"
        INACTIVATED = "INACTIVATED", "Inactivated"
        DELETED = "DELETED", "Deleted"
        ROLE_CHANGED = "ROLE_CHANGED", "Role Changed"
        PRIMARY_ASSIGNED = "PRIMARY_ASSIGNED", "Primary Assigned"
        PRIMARY_REMOVED = "PRIMARY_REMOVED", "Primary Removed"
        VALIDITY_CHANGED = "VALIDITY_CHANGED", "Validity Changed"

    membership = models.ForeignKey(
        "core.UserOrganizationMembership",
        on_delete=models.PROTECT,
        related_name="events",
        help_text="Membresía sobre la cual ocurrió el evento"
    )

    action = models.CharField(
        max_length=50,
        choices=Action.choices,
        help_text="Acción realizada"
    )

    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="membership_events_performed",
        help_text="Usuario que gatilló el evento (puede ser None para acciones de sistema/save default)"
    )

    timestamp = models.DateTimeField(
        auto_now_add=True,
        help_text="Cuándo ocurrió el evento"
    )

    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Información adicional del evento (ej: valores anteriores/nuevos)"
    )

    class Meta:
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["membership"]),
            models.Index(fields=["action"]),
            models.Index(fields=["timestamp"]),
        ]

    def __str__(self):
        return f"[{self.timestamp}] {self.membership} - {self.action}"

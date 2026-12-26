from django.conf import settings
from django.db import models
from django.utils import timezone

class AccessGroupMemberEvent(models.Model):
    """
    ES:
    Registro append-only de los cambios en las membresías de los grupos de acceso.
    """
    membership = models.ForeignKey("core.AccessGroupMember", on_delete=models.CASCADE, related_name="events")
    action = models.CharField(max_length=50, help_text="Acción realizada (ej. ADDED, REMOVED, STATUS_CHANGED)")
    timestamp = models.DateTimeField(default=timezone.now)
    performed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="performed_access_group_events")
    metadata = models.JSONField(default=dict, blank=True, help_text="Información adicional del evento")

    def __str__(self):
        return f"{self.action} on {self.membership} at {self.timestamp}"

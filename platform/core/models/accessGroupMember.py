from django.conf import settings
from django.db import models
from django.utils import timezone

class AccessGroupMember(models.Model):
    """
    ES:
    Representa la membresía de un usuario a un grupo de acceso.
    """
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        DELETED = "DELETED", "Eliminado"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="access_group_memberships", help_text="Usuario asociado")
    group = models.ForeignKey("core.AccessGroup", on_delete=models.CASCADE, related_name="members", help_text="Grupo de acceso")
    
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE, help_text="Estado de la membresía")
    valid_from = models.DateField(default=timezone.now, help_text="Fecha de inicio de validez")
    valid_until = models.DateField(null=True, blank=True, help_text="Fecha de fin de validez")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "group"],
                condition=models.Q(status="ACTIVE"),
                name="uniq_active_access_group_member",
            )
        ]

    def delete(self, *args, **kwargs):
        self.status = self.Status.DELETED
        self.save()

    def __str__(self):
        return f"{self.user} - {self.group}"

from django.db import models

class AccessGroup(models.Model):
    """
    ES:
    Catálogo de grupos de acceso para control de visibilidad y permisos en el sistema.
    """
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        DISABLED = "DISABLED", "Deshabilitado"

    code = models.CharField(max_length=50, unique=True, help_text="Código único del grupo.")
    name = models.CharField(max_length=150, help_text="Nombre del grupo.")
    description = models.TextField(blank=True, null=True, help_text="Descripción del propósito del grupo.")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE, help_text="Estado administrativo del grupo.")

    def __str__(self):
        return self.name

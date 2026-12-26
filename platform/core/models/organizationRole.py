from django.db import models

class OrganizationRole(models.Model):
    """
    ES:
    Catálogo de roles organizacionales.
    Representa: ¿Por qué pertenece el usuario a la organización?
    (ej: MEMBER, CONSULTANT, ANALYST, MANAGER, DIRECTOR)
    """
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"
        DELETED = "DELETED", "Deleted"

    code = models.CharField(max_length=50, unique=True, help_text="Código único del rol")
    name = models.CharField(max_length=100, help_text="Nombre legible del rol")
    description = models.TextField(blank=True, help_text="Descripción opcional del rol")
    
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text="Estado de validez del rol"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"

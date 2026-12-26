from django.db import models


class GovernanceGroup(models.Model):
    """
    ES:
    Representa un comité o grupo formal de gobernanza de datos (DAMA / MDG).

    Agrupa a responsables de negocio, stewards, ética de IA o seguridad para
    coordinar decisiones de gobierno, revisión de solicitudes de acceso y
    definición de políticas sobre activos de datos.

    EN:
    Represents a formal data governance committee or group (DAMA / MDG).
    """

    class CommitteeType(models.TextChoices):
        DAMA_STEWARDSHIP = "DAMA_STEWARDSHIP", "Data Stewardship"
        DATA_OWNERS = "DATA_OWNERS", "Data Owners"
        ETHICS_AI = "ETHICS_AI", "Ética e IA"
        SECURITY = "SECURITY", "Seguridad de Datos"
        CUSTOM = "CUSTOM", "Personalizado"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        DISABLED = "DISABLED", "Deshabilitado"

    code = models.SlugField(
        max_length=64,
        unique=True,
        help_text="Código único legible en URL del comité o grupo de gobernanza.",
    )
    name = models.CharField(
        max_length=150,
        help_text="Nombre del comité o grupo de gobernanza.",
    )
    description = models.TextField(
        blank=True,
        help_text="Propósito, alcance y responsabilidades del comité.",
    )
    committee_type = models.CharField(
        max_length=32,
        choices=CommitteeType.choices,
        default=CommitteeType.DAMA_STEWARDSHIP,
        help_text="Tipo de comité DAMA o de gobernanza.",
    )
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text="Estado administrativo del grupo de gobernanza.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["committee_type", "status"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class DataSourceLocation(models.Model):
    """
    ES:
    Representa el nexo entre un activo lógico (DataSource) y un recurso físico o lógico
    en la infraestructura (TechnicalAsset).

    Responde a las preguntas:
    - ¿Dónde vive o por dónde transita este DataSource?
    - ¿En qué ambientes está desplegado?
    - ¿Dónde estaba alojado hace 6 meses?

    Decisión Arquitectónica (Tabla Intermedia):
    Es MANDATORIO utilizar esta tabla intermedia en lugar de un Foreign Key directo desde
    DataSource hacia TechnicalAsset porque:
    1. Un mismo DataSource puede existir simultáneamente en DEV, QA y PROD.
    2. Puede estar en proceso de migración (ubicación antigua y nueva coexistiendo).
    3. Puede tener réplicas (PRIMARY vs REPLICA) o sitios de contingencia (DR).
    4. Permite trazabilidad histórica mediante valid_from y valid_to.

    RL Catalog NO es una bóveda de contraseñas. El campo location_metadata está 
    explícitamente bloqueado para guardar secretos.
    
    EN:
    Represents the link between a logical asset (DataSource) and a physical or 
    logical resource in the infrastructure (TechnicalAsset).
    """

    class Role(models.TextChoices):
        HOSTS = "HOSTS", "Aloja (Principal)"
        EXPOSES = "EXPOSES", "Expone (API/Endpoint)"
        ROUTES = "ROUTES", "Enruta / Proxy"
        REPLICATES = "REPLICATES", "Réplica (Read-only)"
        BACKUP = "BACKUP", "Respaldo"
        DR = "DR", "Disaster Recovery"
        CACHE = "CACHE", "Caché"
        PROTECTS = "PROTECTS", "Protege / Firewall"
        TRANSITS = "TRANSITS", "Transita"
        OTHER = "OTHER", "Otro"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        MIGRATING = "MIGRATING", "En Migración"

    datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="locations",
        help_text="El activo de datos lógico.",
    )

    technical_asset = models.ForeignKey(
        "core.TechnicalAsset",
        on_delete=models.PROTECT,
        related_name="hosted_datasources",
        help_text="El recurso técnico que lo aloja, procesa o expone.",
    )

    environment = models.ForeignKey(
        "core.DeploymentEnvironment",
        on_delete=models.PROTECT,
        related_name="datasource_locations",
        help_text="El ambiente (ej: DEV, PROD) de esta ubicación específica.",
    )

    role = models.CharField(
        max_length=50,
        choices=Role.choices,
        default=Role.HOSTS,
        help_text="El rol que cumple el TechnicalAsset respecto al DataSource.",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text="Estado actual de esta ubicación.",
    )

    is_primary = models.BooleanField(
        default=False,
        help_text="Indica si esta ubicación es la fuente principal para este ambiente.",
    )

    valid_from = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Fecha desde que el DataSource existe en este recurso técnico.",
    )

    valid_to = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Fecha en la que el DataSource dejó de estar en este recurso (histórico).",
    )

    location_metadata = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Metadata de conexión específica para este despliegue (ej. paths, puertos, db names). "
            "ESTÁ ESTRICTAMENTE PROHIBIDO almacenar contraseñas, tokens o secretos de conexión."
        ),
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_datasource_locations",
        help_text="Usuario que registró la ubicación.",
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="updated_datasource_locations",
        help_text="Usuario que modificó el registro por última vez.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["datasource", "environment", "-is_primary"]
        indexes = [
            models.Index(fields=["datasource", "environment"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"{self.datasource.name} en {self.technical_asset.name} ({self.environment.code})"

    def clean(self):
        super().clean()

        if isinstance(self.location_metadata, dict):
            forbidden_keys = ['password', 'token', 'secret', 'apikey', 'private_key', 'credential']
            for key in self.location_metadata.keys():
                if any(forbidden in key.lower() for forbidden in forbidden_keys):
                    raise ValidationError(
                        "Está prohibido almacenar secretos, contraseñas o tokens en el campo location_metadata. "
                        "RL Catalog es una herramienta de gobierno, no un Vault."
                    )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

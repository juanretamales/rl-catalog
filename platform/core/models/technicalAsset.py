from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class TechnicalAsset(models.Model):
    """
    ES:
    Representa un recurso tecnológico concreto (físico o lógico) relevante para
    el gobierno de datos, como un servidor de base de datos, un clúster de Kubernetes,
    una cuenta de AWS o un API Gateway.

    Límites de alcance:
    RL Catalog NO es una CMDB. Este modelo solo debe registrar activos tecnológicos que:
    1. Alojan un DataSource.
    2. Ejecutan un proceso o Artifact que transforma/publica datos.
    3. Exponen o protegen un DataSource (ej. Proxy, Gateway, Firewall perimetral).
    4. Son necesarios para auditoría, linaje o continuidad de negocio relacionada con datos.

    Reglas de diseño:
    - La relación `parent` representa únicamente contención física o topológica 
      (ej. Datacenter > Servidor > VM > Docker), no dependencias funcionales de red.
    - El campo `metadata` NO debe almacenar secretos (passwords, tokens, API keys, private keys).
      Solo debe almacenar referencias técnicas, IPs, regiones y versiones de OS.

    EN:
    Represents a specific technological resource relevant to data governance.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        MAINTENANCE = "MAINTENANCE", "En Mantenimiento"
        DECOMMISSIONED = "DECOMMISSIONED", "Decomisado"
        UNKNOWN = "UNKNOWN", "Desconocido"

    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        blank=True,
        null=True,
        related_name="children",
        help_text="Contención física o lógica (ej. Cluster > Nodo > Contenedor).",
    )

    technical_asset_type = models.ForeignKey(
        "core.TechnicalAssetType",
        on_delete=models.PROTECT,
        related_name="assets",
        help_text="El tipo de recurso tecnológico (AWS Account, Virtual Machine, etc).",
    )

    code = models.CharField(
        max_length=100,
        unique=True,
        help_text="Código interno único del activo (ej: SRV-DB-01, AWS-PROD-ACC).",
    )

    external_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        db_index=True,
        help_text="ID externo para integraciones de auto-descubrimiento (ej: ARN en AWS, Resource ID).",
    )

    name = models.CharField(
        max_length=255,
        help_text="Nombre humano del activo tecnológico.",
    )

    description = models.TextField(
        blank=True,
        null=True,
        help_text="Descripción del contexto operativo del recurso.",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text="Estado del ciclo de vida del recurso.",
    )

    lifecycle_status = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Estado extendido o específico del proveedor (ej. 'Running', 'Terminated').",
    )

    criticality = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Nivel de criticidad para análisis de impacto.",
    )

    managed_by = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Sistema o método que gestiona el activo (ej. MANUAL, TERRAFORM, AGENT).",
    )

    source = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Origen del dato si fue importado o descubierto.",
    )

    last_seen_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Última vez que el recurso fue detectado (útil para infra efímera).",
    )

    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Configuración técnica, tags cloud, IPs, región, puertos, OS. "
            "¡ADVERTENCIA! NUNCA almacenar secretos, contraseñas, tokens ni API Keys aquí."
        ),
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_technical_assets",
        help_text="Usuario que registró el activo.",
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="updated_technical_assets",
        help_text="Usuario que modificó el activo por última vez.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["status"]),
            models.Index(fields=["technical_asset_type"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"

    def clean(self):
        super().clean()

        if self.parent_id and self.parent_id == self.id:
            raise ValidationError("Un TechnicalAsset no puede ser padre de sí mismo.")

        parent = self.parent
        while parent:
            if parent.id == self.id:
                raise ValidationError("La jerarquía de TechnicalAsset no puede tener ciclos.")
            parent = parent.parent

        # Basic naive check for secrets in JSON keys, though this should be more robust in serializers
        if isinstance(self.metadata, dict):
            forbidden_keys = ['password', 'token', 'secret', 'apikey', 'private_key']
            for key in self.metadata.keys():
                if any(forbidden in key.lower() for forbidden in forbidden_keys):
                    raise ValidationError(
                        "Está prohibido almacenar secretos, contraseñas o tokens en el campo metadata. "
                        "El catálogo de gobierno de datos no es una bóveda de credenciales."
                    )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

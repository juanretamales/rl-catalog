from django.db import models


class TechnicalAssetSpecification(models.Model):
    """
    ES:
    Representa plantillas técnicas o especificaciones precargadas (t-shirt sizes)
    para facilitar el registro manual de TechnicalAssets en RL Catalog.

    Ejemplos: "AWS EC2 t3.medium", "Azure VM Standard_D4s_v5", "On-Premise VM genérica".
    
    Nota de Diseño V1 vs V2:
    - V1 utilizará un catálogo manual mantenido por RL Catalog (fixtures o carga inicial).
    - V2 podrá incorporar sincronización con catálogos oficiales de AWS, Azure, GCP u otros.
    
    Importante:
    Un TechnicalAsset NO depende obligatoriamente de una Specification. La especificación 
    actúa únicamente como plantilla/acelerador de registro. Si el activo cambia sus 
    recursos (ej. se le añade más RAM), esa información evoluciona en el TechnicalAsset 
    directamente.

    EN:
    Represents technical templates or preloaded specifications to facilitate the 
    manual registration of TechnicalAssets in RL Catalog.
    """

    code = models.CharField(
        max_length=100,
        unique=True,
        help_text="Código único de la especificación (ej: aws-ec2-t3-medium).",
    )

    name = models.CharField(
        max_length=255,
        help_text="Nombre visible (ej: EC2 t3.medium).",
    )

    provider_label = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Proveedor al que pertenece esta especificación (ej: AWS, Azure, VMware).",
    )

    service_label = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Familia de servicio (ej: EC2, RDS, Blob Storage).",
    )

    technical_asset_type = models.ForeignKey(
        "core.TechnicalAssetType",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="specifications",
        help_text="El tipo base recomendado para esta plantilla.",
    )

    cpu = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="vCPUs o núcleos. Ej: '2', '4', '8'.",
    )

    memory_gb = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Memoria RAM en Gigabytes.",
    )

    storage_gb = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Almacenamiento base en Gigabytes.",
    )

    architecture = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Arquitectura del procesador (ej: x86_64, arm64).",
    )

    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text="Otros atributos específicos de la plantilla (ej. red máxima, IOPS base).",
    )

    is_active = models.BooleanField(
        default=True,
        help_text="Indica si esta plantilla puede usarse para crear nuevos activos.",
    )

    valid_from = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Fecha de inicio de vigencia de esta especificación.",
    )

    valid_to = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Fecha de fin de vigencia (deprecación por el proveedor).",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["provider_label", "service_label", "name"]
        verbose_name = "Technical Asset Specification"
        verbose_name_plural = "Technical Asset Specifications"

    def __str__(self):
        provider = f"[{self.provider_label}] " if self.provider_label else ""
        return f"{provider}{self.name}"

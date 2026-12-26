from django.core.exceptions import ValidationError
from django.db import models


class TechnicalAssetType(models.Model):
    """
    ES:
    Representa el tipo jerárquico de un recurso tecnológico relevante para el gobierno de datos.

    RL Catalog NO es una CMDB. No se modelan "laptops", "switches de piso" ni "impresoras".
    Este modelo tipifica únicamente infraestructura que aloja, procesa, expone o
    protege activos de datos (ej. Cloud > AWS Account, Compute > Virtual Machine,
    Platform > Kubernetes, Storage > S3 Bucket).

    Soporta jerarquía mediante relación padre-hijo para construir taxonomías técnicas:
        Cloud
            └── AWS Account
        Compute
            └── Virtual Machine
        Platform
            └── Docker
                └── PostgreSQL Container

    EN:
    Represents the hierarchical type of a technical resource relevant to data governance.
    """

    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        blank=True,
        null=True,
        related_name="children",
        help_text=(
            "Tipo padre del TechnicalAssetType. "
            "Permite construir taxonomías como Compute > Virtual Machine."
        ),
    )

    code = models.SlugField(
        max_length=100,
        unique=True,
        help_text="Código único y estable. Ejemplos: aws-account, virtual-machine, kubernetes-cluster.",
    )

    name = models.CharField(
        max_length=255,
        help_text="Nombre visible del tipo de activo técnico.",
    )

    description = models.TextField(
        blank=True,
        null=True,
        help_text="Descripción del tipo de activo y cuándo debe utilizarse en el catálogo.",
    )

    icon = models.TextField(
        blank=True,
        null=True,
        help_text="Icono representativo (Bootstrap icon, SVG) para renderizar grafos de linaje.",
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        help_text="Orden de visualización dentro del mismo nivel jerárquico.",
    )

    is_active = models.BooleanField(
        default=True,
        help_text="Indica si este tipo está activo y disponible.",
    )

    metadata_schema = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Esquema JSON utilizado para validar el campo metadata de los TechnicalAssets "
            "de este tipo. NO ALMACENAR contraseñas ni secretos."
        ),
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación.",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación.",
    )

    class Meta:
        ordering = ["parent__name", "sort_order", "name"]
        verbose_name = "Technical Asset Type"
        verbose_name_plural = "Technical Asset Types"

    def __str__(self):
        return self.full_path

    @property
    def full_path(self):
        ancestors = []
        current = self
        while current:
            ancestors.append(current.name)
            current = current.parent
        return " > ".join(reversed(ancestors))

    def clean(self):
        super().clean()

        if self.parent_id and self.parent_id == self.id:
            raise ValidationError("Un TechnicalAssetType no puede ser padre de sí mismo.")

        parent = self.parent
        while parent:
            if parent.id == self.id:
                raise ValidationError("La jerarquía de TechnicalAssetType no puede tener ciclos.")
            parent = parent.parent

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

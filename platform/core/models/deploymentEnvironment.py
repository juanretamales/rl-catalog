from django.db import models


class DeploymentEnvironment(models.Model):
    """
    ES:
    Representa un ambiente configurable donde puede desplegarse un activo técnico
    o donde vive un DataSource. 
    
    No es un enum cerrado (como DEV, QA, PROD) ya que las organizaciones pueden 
    tener ambientes específicos como UAT, DR, LAB, PRE-PROD, SANDBOX, etc.

    EN:
    Represents a configurable environment where a technical asset is deployed 
    or a DataSource resides.
    """

    code = models.SlugField(
        max_length=50,
        unique=True,
        help_text="Código único. Ej: dev, qa, prod, uat, sandbox.",
    )

    name = models.CharField(
        max_length=100,
        help_text="Nombre visible. Ej: Desarrollo, Producción.",
    )

    description = models.TextField(
        blank=True,
        null=True,
        help_text="Descripción o propósito del ambiente.",
    )

    color = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Color para usar en badges de la UI (hex o clase Bootstrap).",
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        help_text="Orden de visualización (ej: 0=DEV, 100=PROD).",
    )

    is_active = models.BooleanField(
        default=True,
        help_text="Indica si este ambiente puede asignarse a nuevos despliegues.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "Deployment Environment"
        verbose_name_plural = "Deployment Environments"

    def __str__(self):
        return self.name

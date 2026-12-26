from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class DataDomain(models.Model):
    """
    ES:
    Representa un dominio de datos dentro del catálogo.

    Un dominio de datos es una agrupación lógica de DataSources basada en el
    contexto de negocio, área funcional o temática (ej: Finanzas, Salud, RRHH).

    A diferencia de:
    - Tag: que es libre y no estructurado
    - Classification: que permite múltiples dimensiones de categorización

    El DataDomain representa una dimensión principal de organización del dato,
    utilizada para:
        - Navegación del catálogo
        - Agrupación por negocio
        - Gobierno de datos (ownership, responsabilidad)

    Soporta jerarquía (padre-hijo), permitiendo modelar dominios y subdominios.

    Ejemplo:
        Administración
            └── Finanzas
                ├── Contabilidad
                └── Presupuesto

    EN:
    Represents a data domain in the catalog.

    A data domain is a logical grouping of DataSources based on business context,
    functional area, or subject matter.

    Unlike Tags (free-form) or Classifications (multi-dimensional),
    domains represent a primary organizational axis for navigation and governance.

    Supports hierarchical relationships (parent-child).
    """

    class Status(models.TextChoices):
        """
        ES:
        Define el estado del dominio dentro del catálogo.

        ACTIVE:
            Dominio en uso y visible.

        INACTIVE:
            Dominio en desuso, pero aún visible para referencia histórica.

        DELETED:
            Borrado lógico. No debería aparecer en interfaces normales.

        EN:
        Defines the lifecycle status of the domain.
        """
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        DELETED = "DELETED", "Eliminado"

    code = models.CharField(
        max_length=100,
        unique=True,
        help_text=(
            "Código único del dominio. Debe ser corto, estable y no cambiar en el tiempo. "
            "Se utiliza para integraciones, referencias internas y automatizaciones. "
            "Ejemplo: FIN, HR, IT."
        )
    )

    name = models.CharField(
        max_length=255,
        help_text=(
            "Nombre legible del dominio para mostrar en la interfaz. "
            "Ejemplo: Finanzas, Recursos Humanos, Tecnología."
        )
    )

    description = models.TextField(
        blank=True,
        help_text=(
            "Descripción del alcance del dominio. Debe indicar qué tipo de datos agrupa, "
            "qué procesos de negocio cubre y cuáles son sus límites."
        )
    )

    icon = models.TextField(
        blank=True,
        null=True,
        default=None,
        help_text=(
            "Icono representativo del dominio (nombre de icono, SVG o referencia). "
            "Su interpretación depende del frontend."
        )
    )

    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="children",
        help_text=(
            "Dominio padre para construir jerarquía. "
            "Permite modelar subdominios dentro de un dominio mayor. "
            "Ejemplo: 'Finanzas' puede ser padre de 'Contabilidad'."
        )
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text=(
            "Estado del dominio. "
            "Activo: en uso normal. "
            "Inactivo: en desuso pero aún visible. "
            "Eliminado: borrado lógico."
        )
    )

    is_public = models.BooleanField(
        default=True,
        help_text=(
            "Indica si el dominio es visible para todos los usuarios o solo para usuarios autenticados. "
            "Este campo NO controla acceso a los DataSources, solo visibilidad del dominio en la navegación."
        )
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        help_text=(
            "Orden de visualización dentro del mismo nivel jerárquico. "
            "Valores menores se muestran primero."
        )
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del dominio."
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación del dominio."
    )

    class Meta:
        ordering = ["sort_order", "name"]
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["status"]),
            models.Index(fields=["parent"]),
        ]

    def clean(self):
        """
        ES:
        Validaciones del modelo:

        - Evita que un dominio sea padre de sí mismo.
        - Previene inconsistencias en la jerarquía.

        Nota:
        A futuro se puede extender para validar ciclos más complejos
        (ej: evitar loops en múltiples niveles).

        EN:
        Model validation logic.

        Prevents self-referencing parent relationships.
        """
        if self.parent_id and self.parent_id == self.id:
            raise ValidationError("Un dominio no puede ser padre de sí mismo.")

    def __str__(self):
        return self.name

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - Una dimensión principal de organización del catálogo
        - Agrupación lógica de datos por negocio

    ✔ Debe usarse para:
        - Navegación del catálogo
        - Agrupación de DataSources
        - Contexto de negocio
        - Gobierno (ownership futuro)

    ✘ NO debe usarse para:
        - Control de acceso → usar AssetLevel / permisos
        - Clasificaciones múltiples → usar Classification
        - Etiquetado libre → usar Tag

    ✔ Relación esperada:
        - Un DataSource puede pertenecer a uno o más dominios (dependiendo del diseño final)

    ✔ Diferencia clave:
        - DataDomain = eje principal (estructura)
        - Classification = dimensiones múltiples (atributos)
        - Tag = etiquetas libres (flexibilidad)

    ✔ Ejemplo completo:

        DataSource: "Clientes CRM"

        Domain:
            Comercial > Clientes

        Classification:
            - Sensibilidad: PII
            - Madurez: Productivo

        Tags:
            - oracle
            - etl
            - crm

    =========================
    """
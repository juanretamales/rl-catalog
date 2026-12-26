from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class Organization(models.Model):
    """
    ES:
    Representa una unidad organizacional dentro de la institución.

    Una Organization modela la estructura jerárquica real de la organización,
    como áreas, departamentos, divisiones o equipos.

    Su propósito es:
        - Representar ownership (responsabilidad sobre DataSources)
        - Definir contexto organizacional
        - Permitir segmentación de acceso (ej: VisibilityLevel IOR)
        - Facilitar navegación por estructura institucional

    A diferencia de:
        - DataDomain → agrupa por temática de negocio (qué datos)
        - Classification → atributos del dato (cómo es el dato)
        - Tag → etiquetas libres
        - VisibilityLevel → controla acceso

    Organization responde a:
        👉 ¿Qué unidad organizacional es responsable de este activo?

    Soporta jerarquía (padre-hijo), permitiendo modelar estructuras complejas.

    Ejemplo:
        Organización:
            Administración
                ├── Finanzas
                │   └── Presupuesto
                └── Recursos Humanos

    EN:
    Represents an organizational unit within the institution.

    It models the real organizational hierarchy and is used for ownership,
    governance, and access segmentation.
    """

    class Status(models.TextChoices):
        """
        ES:
        Define el estado de la unidad organizacional.

        ACTIVE:
            Unidad en funcionamiento.

        INACTIVE:
            Unidad en desuso pero aún visible para referencia.

        DELETED:
            Borrado lógico (no debería aparecer en interfaces normales).

        EN:
        Defines lifecycle status of the organizational unit.
        """
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        DELETED = "DELETED", "Eliminado"

    code = models.CharField(
        max_length=100,
        unique=True,
        help_text=(
            "Código único de la unidad organizacional. Debe ser estable en el tiempo. "
            "Se utiliza para integraciones, permisos y lógica interna. "
            "Ejemplo: HR, IT, FIN."
        )
    )

    name = models.CharField(
        max_length=255,
        help_text=(
            "Nombre legible de la unidad organizacional. "
            "Ejemplo: Recursos Humanos, División de Tecnología."
        )
    )

    description = models.TextField(
        blank=True,
        help_text=(
            "Descripción de la unidad organizacional, incluyendo su función, "
            "responsabilidades y alcance dentro de la institución."
        )
    )

    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="children",
        help_text=(
            "Unidad organizacional padre. Permite construir la jerarquía organizacional. "
            "Ejemplo: 'Finanzas' puede depender de 'Administración'."
        )
    )

    level = models.PositiveIntegerField(
        default=1,
        help_text=(
            "Nivel jerárquico dentro de la organización. "
            "Ejemplo: 1 = nivel principal, 2 = subunidad, etc. "
            "Se utiliza principalmente para visualización y orden."
        )
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text=(
            "Estado de la unidad organizacional. "
            "Activo: en funcionamiento. "
            "Inactivo: en desuso pero visible. "
            "Eliminado: borrado lógico."
        )
    )

    is_public = models.BooleanField(
        default=True,
        help_text=(
            "Indica si la unidad organizacional es visible para todos los usuarios "
            "o solo para usuarios autenticados. "
            "Este campo NO controla acceso a DataSources, solo visibilidad de la estructura organizacional."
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
        help_text="Fecha de creación de la unidad organizacional."
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación de la unidad organizacional."
    )

    class Meta:
        ordering = ["level", "sort_order", "name"]
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["status"]),
            models.Index(fields=["parent"]),
        ]

    def clean(self):
        """
        ES:
        Validaciones del modelo:

        - Evita que una unidad sea padre de sí misma.
        - Previene inconsistencias básicas en la jerarquía.

        Nota:
        A futuro se puede extender para validar ciclos más complejos.

        EN:
        Model validation logic.
        """
        if self.parent_id and self.parent_id == self.id:
            raise ValidationError("Una unidad no puede ser padre de sí misma.")

    def __str__(self):
        return self.name

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - Estructura organizacional real
        - Unidades responsables de los datos

    ✔ Se usa para:
        - Ownership de DataSources
        - Segmentación de acceso (ej: VisibilityLevel IOR)
        - Contexto organizacional del dato
        - Navegación del catálogo por estructura institucional

    ✔ NO debe usarse para:
        - Clasificar datos → usar DataDomain
        - Etiquetar datos → usar Tag
        - Definir atributos del dato → usar Classification
        - Controlar acceso directamente → usar VisibilityLevel + permisos

    ✔ Diferencia clave:

        Organization = quién es responsable
        DataDomain   = de qué trata el dato
        Classification = cómo es el dato
        Tag = etiquetas libres
        VisibilityLevel = quién puede verlo

    ✔ Ejemplo completo:

        DataSource: "Base Clientes CRM"

        Organization:
            Comercial > Clientes

        DataDomain:
            Social

        Classification:
            - Sensibilidad: PII
            - Madurez: Productivo

        VisibilityLevel:
            RES

    ✔ Nota importante:

        Organization puede usarse para lógica de acceso indirecta,
        por ejemplo:
            VisibilityLevel = IOR
                → solo usuarios de esta organización pueden ver el DataSource

    ✔ Posible mejora futura:
        - agregar relación con usuarios (miembros)
        - agregar roles organizacionales (owner, steward)
        - integrar con permisos/grupos

    =========================
    """
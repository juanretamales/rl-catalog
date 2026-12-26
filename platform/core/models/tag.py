from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class Tag(models.Model):
    """
    ES:
    Representa una etiqueta libre asociada a un DataSource u otros activos del catálogo.

    Los Tags permiten clasificar y describir activos de forma flexible, sin una
    estructura rígida ni reglas estrictas.

    Se utilizan principalmente para:
        - Búsqueda y filtrado
        - Organización informal
        - Agrupaciones ad-hoc
        - Mejora de la experiencia de usuario

    A diferencia de:
        - Classification → estructurada, controlada, con reglas
        - DataDomain → eje principal de negocio
        - VisibilityLevel → control de acceso

    Tag:
        ✔ Es libre (no requiere pertenecer a una categoría)
        ✔ No tiene impacto en seguridad
        ✔ No tiene validaciones fuertes
        ✔ Es altamente flexible

    EN:
    Represents a free-form label that can be assigned to DataSources or other assets.

    Tags are used for flexible categorization, search, and user experience,
    without strict governance rules.
    """

    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        INACTIVE = 'INACTIVE', 'Inactive'
        DELETED = 'DELETED', 'Deleted'

    name = models.CharField(
        max_length=255,
        help_text=(
            "Nombre del tag. Debe ser corto y representativo. "
            "Ejemplo: 'etl', 'oracle', 'crm', 'legacy'."
        )
    )

    description = models.TextField(
        blank=True,
        null=True,
        help_text=(
            "Descripción opcional del tag, para explicar su significado "
            "y cuándo debería utilizarse."
        )
    )

    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Metadata adicional opcional del tag. "
            "Puede incluir información para UI o comportamiento visual, como:\n"
            "- color\n"
            "- icono\n"
            "- slug para URL\n"
            "- grupo visual\n\n"
            "Este campo no debe usarse para lógica crítica del sistema."
        )
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text="Estado actual del tag (ej. ACTIVE, DELETED)."
    )

    def __str__(self):
        return self.name

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - Etiquetas libres y flexibles
        - Clasificación no estructurada

    ✔ Se usa para:
        - Búsqueda rápida
        - Filtros en UI
        - Organización informal
        - Enriquecimiento de metadatos

    ✔ NO debe usarse para:
        - Control de acceso → usar VisibilityLevel
        - Clasificaciones formales → usar Classification
        - Estructura de negocio → usar DataDomain

    ✔ Diferencia clave:

        Tag = flexible, libre, sin reglas
        Classification = estructurado, con reglas
        DataDomain = eje principal de negocio

    ✔ Ejemplo:

        DataSource: "Clientes CRM"

        Tags:
            - oracle
            - etl
            - crm
            - legacy

        Classification:
            - Sensibilidad: PII
            - Madurez: Productivo

    ✔ Recomendación:

        Mantener los tags simples y reutilizables.
        Evitar duplicados semánticos (ej: 'etl' vs 'ETL').

    ✔ Mejora futura opcional:

        - normalizar nombres (lowercase)
        - agregar slug real (SlugField)
        - agregar agrupación visual de tags (TagGroup)

    =========================
    """
import hashlib

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models

class DataSourceStructure(models.Model):
    """
    ES:
    Representa una estructura técnica interna asociada a un DataSource.

    DataSourceStructure / DataSourceField → metadata estructurada del catálogo

    Este modelo permite registrar componentes estructurales del activo de datos,
    especialmente cuando el DataSource tiene una forma técnica compuesta o navegable,
    por ejemplo:

        - tablas
        - vistas
        - esquemas
        - colecciones
        - endpoints
        - hojas
        - buckets lógicos
        - recursos internos

    Su objetivo es modelar el detalle técnico del DataSource sin convertirlo en
    la unidad principal del catálogo.

    Esto permite mantener la filosofía del sistema:

        - DataSource = activo principal, visible para negocio
        - DataSourceStructure = detalle técnico interno, visible en contexto técnico

    Es especialmente útil cuando un DataSource representa algo más grande que una sola tabla,
    por ejemplo:
        - una base de datos completa
        - una API con múltiples endpoints
        - un archivo Excel con múltiples hojas
        - un bucket con múltiples objetos relevantes
        - un sistema con varias entidades internas

    A diferencia de:
        - DataSource → activo catalogable principal
        - DataSourceType → categoría técnica del activo
        - DataSourceStructure → componente técnico interno del activo

    Responde a:
        👉 ¿Qué partes técnicas componen este DataSource?

    EN:
    Represents an internal technical structure associated with a DataSource.

    It models internal technical components such as tables, views, endpoints,
    collections, sheets, or other structural units, while keeping DataSource
    as the primary catalog entity.
    """

    class Kind(models.TextChoices):
        """
        ES:
        Tipo de componente estructural dentro del DataSource.

        TABLE:
            Tabla de base de datos.

        VIEW:
            Vista de base de datos.

        SCHEMA:
            Esquema o namespace técnico.

        COLLECTION:
            Colección documental o estructura similar.

        ENDPOINT:
            Endpoint de API.

        SHEET:
            Hoja dentro de un archivo tipo Excel o similar.

        MODEL_VERSION:
            Versión o alias de un modelo de IA/ML (ej. champion, production).

        TOOL:
            Herramienta o función invocable por agentes (ej. tool MCP).

        RESOURCE:
            Recurso interno genérico cuando no aplica otro tipo.

        OTHER:
            Otro tipo de componente estructural.

        EN:
        Type of internal structural component.
        """
        TABLE = "TABLE", "Tabla"
        VIEW = "VIEW", "Vista"
        SCHEMA = "SCHEMA", "Esquema"
        COLLECTION = "COLLECTION", "Colección"
        ENDPOINT = "ENDPOINT", "Endpoint"
        SHEET = "SHEET", "Hoja"
        MODEL_VERSION = "MODEL_VERSION", "Versión de modelo"
        TOOL = "TOOL", "Herramienta / Tool"
        RESOURCE = "RESOURCE", "Recurso"
        OTHER = "OTHER", "Otro"

    class Status(models.TextChoices):
        """
        ES:
        Estado del componente estructural.

        ACTIVE:
            Estructura vigente y utilizable.

        DISABLED:
            Estructura deshabilitada temporalmente.

        DEPRECATED:
            Estructura obsoleta, pero aún registrada.

        DELETED:
            Borrado lógico.

        EN:
        Lifecycle status of the structural component.
        """
        ACTIVE = "ACTIVE", "Activo"
        DISABLED = "DISABLED", "Deshabilitado"
        DEPRECATED = "DEPRECATED", "Obsoleto"
        DELETED = "DELETED", "Eliminado"

    datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="structures",
        help_text=(
            "DataSource al que pertenece esta estructura técnica interna."
        )
    )

    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="children",
        help_text=(
            "Estructura padre, si esta estructura forma parte de otra. "
            "Permite modelar jerarquías técnicas, por ejemplo esquema → tabla "
            "o archivo → hoja."
        )
    )

    kind = models.CharField(
        max_length=20,
        choices=Kind.choices,
        default=Kind.RESOURCE,
        help_text=(
            "Tipo de estructura técnica interna. "
            "Ejemplo: tabla, vista, endpoint, hoja, colección."
        )
    )

    name = models.CharField(
        max_length=255,
        help_text=(
            "Nombre técnico o funcional de la estructura interna. "
            "Ejemplo: clientes, ventas_mensuales, /api/v1/customers, Hoja1."
        )
    )

    display_name = models.CharField(
        max_length=255,
        blank=True,
        help_text=(
            "Nombre legible para mostrar en la interfaz, si se quiere diferenciar "
            "del nombre técnico."
        )
    )

    description = models.TextField(
        blank=True,
        help_text=(
            "Descripción opcional de la estructura técnica, su propósito o contenido."
        )
    )

    source_description = models.TextField(
        blank=True,
        default="",
        help_text="Comentario técnico original extraído de la fuente (COMMENT DDL)."
    )

    path = models.CharField(
        max_length=500,
        blank=True,
        help_text=(
            "Ruta lógica o técnica de la estructura dentro del DataSource. "
            "Ejemplo: public.clientes, workbook/Hoja1, /api/v1/customers."
        )
    )

    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Metadatos técnicos específicos de esta estructura interna. "
            "Ejemplo: esquema, owner técnico, método HTTP, cantidad de campos, etc."
        )
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        help_text=(
            "Orden de visualización dentro del mismo nivel jerárquico."
        )
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text="Estado actual de la estructura técnica."
    )

    is_dropped_in_source = models.BooleanField(
        default=False,
        help_text="Indica si la estructura (tabla/vista) fue eliminada en el motor origen por el DBA."
    )

    dropped_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha y hora en que se detectó la eliminación de la estructura en el motor."
    )

    current_version = models.CharField(
        max_length=50,
        default="v1.0.0",
        help_text="Versión semántica actual del esquema de esta estructura."
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_datasource_structures",
        help_text="Usuario que creó o registró esta estructura."
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación de la estructura."
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_datasource_structures",
        help_text="Último usuario que modificó esta estructura."
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación de la estructura."
    )

    class Meta:
        ordering = ["datasource", "parent_id", "sort_order", "name"]
        unique_together = [("datasource", "parent", "name", "kind")]
        indexes = [
            models.Index(fields=["datasource"]),
            models.Index(fields=["datasource", "id"]),
            models.Index(fields=["parent"]),
            models.Index(fields=["kind"]),
            models.Index(fields=["status"]),
            models.Index(fields=["name"]),
        ]

    def clean(self):
        """
        ES:
        Validaciones del modelo:

        - Evita que una estructura sea padre de sí misma.
        - Si existe parent, debe pertenecer al mismo DataSource.
        - Mantiene coherencia en la jerarquía técnica interna.

        EN:
        Validation logic for hierarchical internal structures.
        """
        super().clean()

        if self.parent_id and self.parent_id == self.id:
            raise ValidationError(
                "Una estructura no puede ser padre de sí misma."
            )

        if self.parent and self.parent.datasource_id != self.datasource_id:
            raise ValidationError(
                {"parent": "La estructura padre debe pertenecer al mismo DataSource."}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.display_name or self.name

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - detalle técnico interno de un DataSource
        - partes o componentes estructurales del activo
        - una capa técnica opcional y secundaria en la experiencia del catálogo

    ✔ Se usa para:
        - modelar tablas o vistas dentro de una base de datos
        - modelar endpoints dentro de una API
        - modelar hojas dentro de un archivo Excel
        - modelar componentes técnicos sin que pasen a ser el activo principal

    ✔ Diferencia conceptual:

        DataSource = activo principal del catálogo
        DataSourceStructure = componente técnico interno del activo

    ✔ Filosofía de diseño:
        El sistema está centrado en DataSource, no en tabla.
        DataSourceStructure existe para exponer detalle técnico cuando sea útil,
        normalmente en una pestaña o vista especializada.

    ✔ Ejemplos:

        DataSource: "Base CRM"
        Structures:
            - public (SCHEMA)
                - clientes (TABLE)
                - ventas (TABLE)

        DataSource: "API Comercial"
        Structures:
            - /api/v1/customers (ENDPOINT)
            - /api/v1/orders (ENDPOINT)

        DataSource: "Libro Excel Presupuesto"
        Structures:
            - Hoja1 (SHEET)
            - Resumen (SHEET)

    ✔ No debe usarse para:
        - reemplazar DataSource como entidad central
        - modelar permisos o gobernanza por sí solo
        - esconder indefinidamente metadata estructurada en attachments

    ✔ Recomendación:
        Mostrar esta información como detalle técnico, no como vista principal,
        para no sobrecargar a usuarios no técnicos.

    ✔ Posibles mejoras futuras:
        - agregar campo is_primary
        - agregar identificador externo del origen
        - asociar calidad a nivel estructura
        - integrar con campos/columnas en un modelo posterior
        - soportar sincronización automática desde plugins

    =========================
    """
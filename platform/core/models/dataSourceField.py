from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models

class DataSourceField(models.Model):
    """
    ES:
    Representa un campo/columna dentro de una estructura técnica de un DataSource.

    DataSourceStructure / DataSourceField → metadata estructurada del catálogo

    Este modelo permite describir el nivel más granular del dato,
    normalmente asociado a:

        - columnas de tablas
        - atributos de vistas
        - propiedades de documentos
        - campos de respuestas de API

    Es el complemento de DataSourceStructure, y permite construir:

        - metadata técnica detallada
        - clasificación de datos (PII, sensible, etc.)
        - data quality a nivel campo (futuro)
        - documentación fina del dato

    Filosofía del sistema:

        DataSource → activo principal (negocio)
        DataSourceStructure → componente técnico
        DataSourceField → detalle más fino (campo)

    Este modelo NO es visible por defecto para todos los usuarios,
    y normalmente se expone en vistas técnicas.

    Responde a:
        👉 ¿Qué campos componen esta estructura y qué significan?

    EN:
    Represents a field/column inside a DataSourceStructure.

    Provides the lowest level of metadata granularity for data assets.
    """

    class DataType(models.TextChoices):
        """
        ES:
        Tipo de dato del campo.

        STRING:
            Texto.

        INTEGER:
            Número entero.

        FLOAT:
            Número decimal.

        BOOLEAN:
            Verdadero/Falso.

        DATE:
            Fecha.

        DATETIME:
            Fecha y hora.

        JSON:
            Objeto JSON.

        OTHER:
            Otro tipo no categorizado.

        EN:
        Data type of the field.
        """
        STRING = "STRING", "String"
        INTEGER = "INTEGER", "Integer"
        FLOAT = "FLOAT", "Float"
        BOOLEAN = "BOOLEAN", "Boolean"
        DATE = "DATE", "Date"
        DATETIME = "DATETIME", "Datetime"
        JSON = "JSON", "JSON"
        OTHER = "OTHER", "Other"

    class Status(models.TextChoices):
        """
        ES:
        Estado del campo.

        ACTIVE:
            Campo vigente.

        DEPRECATED:
            Campo en desuso.

        MISSING_IN_SOURCE:
            Campo no detectado en el motor de base de datos origen por el probe.

        DELETED:
            Campo eliminado (borrado lógico).

        EN:
        Lifecycle status of the field.
        """
        ACTIVE = "ACTIVE", "Activo"
        DEPRECATED = "DEPRECATED", "Obsoleto"
        MISSING_IN_SOURCE = "MISSING_IN_SOURCE", "No detectado en origen"
        DELETED = "DELETED", "Eliminado"

    structure = models.ForeignKey(
        "core.DataSourceStructure",
        on_delete=models.CASCADE,
        related_name="fields",
        help_text="Estructura a la que pertenece este campo (tabla, endpoint, hoja, etc.)"
    )

    name = models.CharField(
        max_length=255,
        help_text="Nombre técnico del campo (ej: customer_id, fecha_venta, total_amount)."
    )

    display_name = models.CharField(
        max_length=255,
        blank=True,
        help_text="Nombre legible del campo para mostrar en UI."
    )

    description = models.TextField(
        blank=True,
        help_text="Descripción del campo, su significado y uso."
    )

    source_description = models.TextField(
        blank=True,
        default="",
        help_text="Comentario técnico original extraído de la base de datos (COMMENT DDL)."
    )

    is_missing_in_source = models.BooleanField(
        default=False,
        help_text="Indica si la columna dejó de ser detectada en el motor origen por el probe."
    )

    missing_since = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha y hora en que se detectó la ausencia del campo en el motor."
    )

    data_type = models.CharField(
        max_length=20,
        choices=DataType.choices,
        default=DataType.OTHER,
        help_text="Tipo de dato del campo."
    )

    is_nullable = models.BooleanField(
        default=True,
        help_text="Indica si el campo permite valores nulos."
    )

    is_primary_key = models.BooleanField(
        default=False,
        help_text="Indica si el campo forma parte de la clave primaria."
    )

    is_foreign_key = models.BooleanField(
        default=False,
        help_text="Indica si el campo es clave foránea."
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        help_text="Orden de visualización del campo dentro de la estructura."
    )

    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Metadatos adicionales del campo. "
            "Ejemplo: longitud, precisión, constraints, valores permitidos, etc."
        )
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text="Estado del campo."
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_datasource_fields",
        help_text="Usuario que registró este campo."
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_datasource_fields",
        help_text="Usuario que actualizó este campo."
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["structure_id", "sort_order", "name"]
        unique_together = [("structure", "name")]
        indexes = [
            models.Index(fields=["structure"]),
            models.Index(fields=["structure", "id"]),
            models.Index(fields=["name"]),
            models.Index(fields=["data_type"]),
            models.Index(fields=["status"]),
        ]

    def clean(self):
        """
        ES:
        Validaciones:

        - Evita múltiples primary keys contradictorias si decides limitar a una
        - Mantiene consistencia dentro de la estructura

        EN:
        Validation logic for field consistency.
        """
        super().clean()

        # Ejemplo de validación opcional futura:
        # if self.is_primary_key:
        #     qs = DataSourceField.objects.filter(
        #         structure=self.structure,
        #         is_primary_key=True
        #     ).exclude(pk=self.pk)
        #     if qs.exists():
        #         raise ValidationError("Ya existe una primary key en esta estructura.")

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
        - el nivel más granular del dato
        - columnas o atributos dentro de una estructura

    ✔ Se usa para:
        - documentar campos
        - clasificar datos (PII, sensible, etc.)
        - análisis técnico
        - calidad de datos futura

    ✔ Jerarquía completa:

        DataSource → DataSourceStructure → DataSourceField

    ✔ Ejemplo:

        DataSource: "Base CRM"
        Structure: "clientes"
        Fields:
            - id (INTEGER, PK)
            - nombre (STRING)
            - email (STRING, PII)
            - fecha_creacion (DATETIME)

    ✔ Importante:

        - este nivel no debe ser obligatorio para usar el catálogo
        - es un detalle técnico opcional
        - se recomienda mostrarlo en vistas especializadas

    ✔ No debe usarse para:
        - representar datasets completos
        - reemplazar estructuras

    ✔ Buenas prácticas:

        - mantener nombres técnicos consistentes
        - usar description para significado de negocio
        - usar metadata para detalles técnicos específicos

    ✔ Posibles mejoras futuras:
        - clasificación (PII, sensible)
        - calidad (null rate, uniqueness, etc.)
        - relaciones entre campos
        - lineage a nivel campo
        - constraints más estrictos

    =========================
    """
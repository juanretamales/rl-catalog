from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Classification(models.Model):
    """
    ES:
    Representa una dimensión formal de clasificación dentro del catálogo.

    Se usa para definir criterios estructurados y reutilizables que permiten
    clasificar DataSources bajo distintas dimensiones de negocio o gobierno,
    por ejemplo:
        - Sensibilidad
        - Calidad
        - Madurez
        - Criticidad
        - Origen

    A diferencia de Tag:
        - Tag es libre y flexible
        - Classification es controlada y estructurada

    Una Classification no se asigna directamente al DataSource.
    Lo que se asigna son sus opciones (ClassificationOption).

    EN:
    Represents a formal classification dimension in the catalog.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        DELETED = "DELETED", "Eliminado"

    code = models.CharField(
        max_length=100,
        unique=True,
        help_text=(
            "Código único de la clasificación. Debe ser estable y útil para lógica "
            "interna, integraciones o validaciones. Ejemplo: SENSITIVITY, QUALITY, MATURITY."
        )
    )

    name = models.CharField(
        max_length=255,
        help_text=(
            "Nombre legible de la clasificación para mostrar en la interfaz. "
            "Ejemplo: Sensibilidad, Calidad, Madurez."
        )
    )

    description = models.TextField(
        blank=True,
        help_text=(
            "Descripción del propósito de esta clasificación, su significado y "
            "cómo debe utilizarse dentro del catálogo."
        )
    )

    is_multivalue = models.BooleanField(
        default=False,
        help_text=(
            "Indica si un DataSource puede tener múltiples opciones de esta clasificación. "
            "Ejemplo: Sensibilidad podría permitir varios valores; Madurez normalmente no."
        )
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text=(
            "Estado de la clasificación. Activo para uso normal, Inactivo para "
            "clasificaciones deshabilitadas y Eliminado para borrado lógico."
        )
    )

    is_public = models.BooleanField(
        default=True,
        help_text=(
            "Indica si esta clasificación puede mostrarse libremente en la interfaz "
            "o si debe restringirse a usuarios autenticados o internos."
        )
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        help_text=(
            "Orden de visualización de la clasificación en la interfaz. "
            "Valores menores se muestran primero."
        )
    )

    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Metadata adicional opcional para UI o lógica complementaria, como colores, "
            "íconos, configuraciones visuales, etc."
        )
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación de la clasificación."
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación de la clasificación."
    )

    class Meta:
        ordering = ["sort_order", "name"]
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return self.name

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa una dimensión formal de clasificación.

    ✔ Ejemplos:
        - Sensibilidad
        - Calidad
        - Madurez
        - Criticidad

    ✔ No se asigna directamente al DataSource.
      Lo que se asigna son sus opciones mediante DataSourceClassification.

    ✔ Diferencia clave:
        - Classification = criterio
        - ClassificationOption = valor posible
        - DataSourceClassification = asignación del valor al DataSource

    ✔ Ejemplo:
        Classification: Sensibilidad
        Options:
            - Contiene datos personales
            - Contiene datos sensibles
            - No contiene datos personales
    =========================
    """


class ClassificationOption(models.Model):
    """
    ES:
    Representa un valor posible dentro de una Classification.

    Ejemplo:
        Classification: Sensibilidad
        Options:
            - Contiene datos personales
            - Contiene datos sensibles
            - No contiene datos personales

    Estas opciones son las que finalmente se asignan a un DataSource.

    EN:
    Represents a possible value inside a Classification.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        DELETED = "DELETED", "Eliminado"

    classification = models.ForeignKey(
        Classification,
        on_delete=models.CASCADE,
        related_name="options",
        help_text=(
            "Clasificación a la que pertenece esta opción. "
            "Ejemplo: la opción 'Contiene datos personales' pertenece a 'Sensibilidad'."
        )
    )

    code = models.CharField(
        max_length=100,
        help_text=(
            "Código único dentro de la clasificación. Debe ser estable y servir para "
            "lógica interna. Ejemplo: HAS_PERSONAL_DATA, CERTIFIED, PRODUCTIVE."
        )
    )

    name = models.CharField(
        max_length=255,
        help_text=(
            "Nombre legible de la opción para mostrar en la interfaz. "
            "Ejemplo: Contiene datos personales, Certificado, Productivo."
        )
    )

    description = models.TextField(
        blank=True,
        help_text=(
            "Descripción del significado de esta opción y los criterios para asignarla."
        )
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text=(
            "Estado de la opción dentro de la clasificación. Activo para uso normal, "
            "Inactivo para deshabilitada y Eliminado para borrado lógico."
        )
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        help_text=(
            "Orden de visualización de esta opción dentro de su clasificación. "
            "Valores menores se muestran primero."
        )
    )

    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Metadata adicional opcional para UI o reglas complementarias, como color, "
            "ícono, prioridad visual, etc."
        )
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación de la opción."
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación de la opción."
    )

    class Meta:
        ordering = ["classification__sort_order", "sort_order", "name"]
        unique_together = [("classification", "code")]
        indexes = [
            models.Index(fields=["classification"]),
            models.Index(fields=["code"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"{self.classification.name} - {self.name}"

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Cada opción pertenece a una sola clasificación.

    ✔ Ejemplo:
        Classification: Madurez
        Options:
            - Borrador
            - En desarrollo
            - Productivo

    ✔ Estas opciones son las que se asignan al DataSource.

    ✔ No mezclar con Tag:
        - Option pertenece a una estructura formal
        - Tag sigue siendo una etiqueta libre
    =========================
    """


class DataSourceClassification(models.Model):
    """
    ES:
    Representa la asignación de una ClassificationOption a un DataSource.

    Este modelo materializa la clasificación concreta de un DataSource.

    Ejemplo:
        DataSource: Clientes CRM
        Classification: Sensibilidad
        Option: Contiene datos personales

    También permite validar que una clasificación single-value no tenga más
    de una opción asignada al mismo DataSource.

    EN:
    Represents the assignment of a ClassificationOption to a DataSource.
    """

    datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="classification_assignments",
        help_text=(
            "DataSource al que se le asigna esta opción de clasificación."
        )
    )

    option = models.ForeignKey(
        ClassificationOption,
        on_delete=models.CASCADE,
        related_name="datasource_assignments",
        help_text=(
            "Opción específica de clasificación asignada al DataSource."
        )
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_datasource_classifications",
        help_text=(
            "Usuario que realizó la asignación de esta clasificación al DataSource."
        )
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación de la asignación."
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación de la asignación."
    )

    class Meta:
        unique_together = [("datasource", "option")]
        indexes = [
            models.Index(fields=["datasource"]),
            models.Index(fields=["option"]),
        ]

    def clean(self):
        """
        ES:
        Valida que si la clasificación asociada a la opción no permite múltiples valores,
        entonces el DataSource no tenga otra opción de esa misma clasificación.

        Ejemplo:
            Si 'Madurez' es single-value, un DataSource no puede tener a la vez:
                - En desarrollo
                - Productivo

        EN:
        Ensures that single-value classifications do not have more than one assigned
        option per DataSource.
        """
        if not self.option_id or not self.datasource_id:
            return

        classification = self.option.classification

        if not classification.is_multivalue:
            exists = DataSourceClassification.objects.filter(
                datasource=self.datasource,
                option__classification=classification
            ).exclude(pk=self.pk).exists()

            if exists:
                raise ValidationError(
                    {
                        "option": (
                            f"La clasificación '{classification.name}' no permite múltiples valores "
                            f"para un mismo DataSource."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.datasource} -> {self.option}"

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo une:
        - un DataSource
        - una opción de clasificación

    ✔ No une directamente con Classification porque lo que se asigna es el valor concreto.

    ✔ Ejemplo:
        DataSource: Clientes CRM
        Option: Contiene datos personales

    ✔ Validación:
        Si la clasificación es single-value, no permite más de una opción de esa
        misma clasificación en el mismo DataSource.

    ✔ Si la clasificación es multivalue, sí puede tener varias opciones.

    Ejemplo:
        Classification: Sensibilidad (multivalue=True)
        DataSource puede tener:
            - Contiene datos personales
            - Contiene datos sensibles

        Classification: Madurez (multivalue=False)
        DataSource solo puede tener una:
            - Borrador
            - En desarrollo
            - Productivo
    =========================
    """


class DataSourceFieldClassification(models.Model):
    """
    ES:
    Representa la asignación de una ClassificationOption a un DataSourceField.

    Este modelo materializa la clasificación concreta de un campo/columna.

    Ejemplo:
        DataSource: Clientes CRM
        Structure: clientes
        Field: email
        Classification: PII
        Option: Alta

    EN:
    Represents the assignment of a ClassificationOption to a DataSourceField.
    """

    field = models.ForeignKey(
        "core.DataSourceField",
        on_delete=models.CASCADE,
        related_name="classification_assignments",
        help_text=(
            "Campo o columna al que se le asigna esta opción de clasificación."
        )
    )

    option = models.ForeignKey(
        ClassificationOption,
        on_delete=models.CASCADE,
        related_name="field_assignments",
        help_text=(
            "Opción específica de clasificación asignada al campo."
        )
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_field_classifications",
        help_text=(
            "Usuario que realizó la asignación de esta clasificación al campo."
        )
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación de la asignación."
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación de la asignación."
    )

    class Meta:
        unique_together = [("field", "option")]
        indexes = [
            models.Index(fields=["field"]),
            models.Index(fields=["option"]),
        ]

    def clean(self):
        """
        ES:
        Valida que si la clasificación asociada a la opción no permite múltiples valores,
        entonces el campo no tenga otra opción de esa misma clasificación.

        EN:
        Ensures that single-value classifications do not have more than one assigned
        option per field.
        """
        if not self.option_id or not self.field_id:
            return

        classification = self.option.classification

        if not classification.is_multivalue:
            exists = DataSourceFieldClassification.objects.filter(
                field=self.field,
                option__classification=classification
            ).exclude(pk=self.pk).exists()

            if exists:
                raise ValidationError(
                    {
                        "option": (
                            f"La clasificación '{classification.name}' no permite múltiples valores "
                            f"para un mismo campo."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.field} -> {self.option}"
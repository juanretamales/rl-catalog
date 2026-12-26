from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class DataSourceDomain(models.Model):
    """
    ES:
    Representa la relación entre un DataSource y un DataDomain.

    Permite asociar un activo de datos a uno o más dominios de negocio,
    reflejando el contexto temático o funcional al que pertenece.

    El modelo soporta un dominio principal opcional, sin obligarlo aún,
    para no amarrar prematuramente el diseño del catálogo.

    Regla recomendada:
        - un DataSource debería tener un dominio principal claro
        - puede tener dominios adicionales en casos transversales

    EN:
    Represents the relationship between a DataSource and a DataDomain.
    """

    datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="domain_links",
        help_text="Fuente de datos a la que se le está asignando un dominio de negocio."
    )

    domain = models.ForeignKey(
        "core.DataDomain",
        on_delete=models.PROTECT,
        related_name="datasource_links",
        help_text=(
            "Dominio de datos que clasifica el contenido de la fuente según "
            "su significado de negocio (ej: Finanzas, RRHH, Ventas)."
        )
    )

    is_primary = models.BooleanField(
        default=False,
        help_text=(
            "Indica si este es el dominio principal de la fuente de datos. "
            "Solo debe existir un dominio primario por DataSource. "
            "Se usa para priorizar clasificación, navegación y reporting. "
            "Si no existe uno primario, la consulta podrá resolver un fallback."
        )
    )

    class Meta:
        unique_together = [("datasource", "domain")]
        indexes = [
            models.Index(fields=["datasource"]),
            models.Index(fields=["domain"]),
            models.Index(fields=["is_primary"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["datasource"],
                condition=models.Q(is_primary=True),
                name="unique_primary_domain_per_datasource"
            )
        ]

    def clean(self):
        """
        ES:
        Valida que solo exista un dominio primario por DataSource.

        Nota de diseño:
        El modelo permite múltiples dominios por flexibilidad, pero la
        recomendación funcional es mantener uno principal y pocos secundarios.

        EN:
        Ensures that only one primary domain exists per DataSource.
        """
        super().clean()
        if self.is_primary:
            qs = self.__class__.objects.filter(
                datasource=self.datasource,
                is_primary=True
            ).exclude(pk=self.pk)

            if qs.exists():
                raise ValidationError(
                    "Ya existe un dominio primario para este DataSource."
                    )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.datasource} - {self.domain}"

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ El modelo permite múltiples dominios por flexibilidad.

    ✔ Uso recomendado:
        - 1 dominio principal
        - 0 o pocos dominios complementarios

    ✔ Se permiten dominios adicionales para casos transversales,
      pero no deberían ser la norma.

    ✔ Si no existe un dominio principal explícito:
        - el sistema puede resolver uno en lectura como fallback
        - ese fallback no altera los datos persistidos

    ✔ A futuro esta política puede endurecerse mediante:
        - configuración
        - validaciones adicionales
        - reglas institucionales

    =========================
    """
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class DataSourceOrganization(models.Model):
    """
    ES:
    Representa la relación explícita entre un DataSource y una Organization.

    Este modelo permite asociar un activo de datos a una o más unidades
    organizacionales, reflejando responsabilidad, participación o vínculo
    institucional con el activo.

    La relación se guarda de forma directa y explícita, es decir:
        - solo se persiste la organización realmente asignada
        - no se duplican automáticamente sus padres o ancestros jerárquicos

    Esto permite mantener el modelo limpio y evitar inconsistencias cuando
    cambie la estructura organizacional.

    La jerarquía organizacional se resuelve en lectura o consulta, no en la
    persistencia de esta tabla.

    Además, el modelo permite:
        - distinguir el tipo de relación con la organización
        - marcar una organización principal
        - soportar múltiples organizaciones por DataSource

    Ejemplos de uso:
        - una unidad dueña del activo
        - una unidad steward o responsable operativa
        - una unidad relacionada o consumidora

    A diferencia de:
        - DataDomain → clasifica el dato por temática o negocio
        - Classification → describe atributos del dato
        - Tag → etiqueta libre del dato

    Organization responde a:
        👉 ¿Qué unidad organizacional está vinculada o es responsable de este activo?

    EN:
    Represents the explicit relationship between a DataSource and an Organization.

    This model stores direct organizational assignments only.
    Hierarchical inheritance (parents/ancestors) should be resolved at query time,
    not duplicated in the database.
    """

    class RelationType(models.TextChoices):
        """
        ES:
        Define el tipo de relación entre una organización y un DataSource.

        OWNER:
            Unidad organizacional dueña o responsable principal del activo.

        STEWARD:
            Unidad que administra, mantiene o vela por el activo.

        CONTRIBUTOR:
            Unidad que participa en la generación, mantenimiento o enriquecimiento
            del activo, pero no necesariamente es la responsable principal.

        CONSUMER:
            Unidad que utiliza el activo de manera relevante, aunque no lo administre.

        RELATED:
            Relación general o contextual con el activo, sin un rol más específico.

        EN:
        Defines the type of relationship between an organization and a DataSource.
        """
        OWNER = "OWNER", "Owner"
        STEWARD = "STEWARD", "Steward"
        CONTRIBUTOR = "CONTRIBUTOR", "Contributor"
        CONSUMER = "CONSUMER", "Consumer"
        RELATED = "RELATED", "Related"

    datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="organization_links",
        help_text=(
            "DataSource al que se le asigna la organización. "
            "Representa el activo de datos vinculado a una unidad organizacional."
        )
    )

    organization = models.ForeignKey(
        "core.Organization",
        on_delete=models.PROTECT,
        related_name="datasource_links",
        help_text=(
            "Unidad organizacional asociada directamente al DataSource. "
            "No implica que sus padres se guarden automáticamente; la jerarquía "
            "se resuelve en consulta."
        )
    )

    relation_type = models.CharField(
        max_length=20,
        choices=RelationType.choices,
        default=RelationType.RELATED,
        help_text=(
            "Tipo de vínculo entre la organización y el DataSource. "
            "Permite distinguir ownership, stewardship, contribución, consumo "
            "u otras relaciones institucionales."
        )
    )

    is_primary = models.BooleanField(
        default=False,
        help_text=(
            "Indica si esta es la organización principal del DataSource. "
            "Solo debería existir una organización principal por DataSource. "
            "Se utiliza para priorizar navegación, ownership y reporting."
        )
    )

    class Meta:
        unique_together = [("datasource", "organization", "relation_type")]
        indexes = [
            models.Index(fields=["datasource"]),
            models.Index(fields=["organization"]),
            models.Index(fields=["organization", "datasource"]),
            models.Index(fields=["relation_type"]),
            models.Index(fields=["is_primary"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["datasource"],
                condition=models.Q(is_primary=True),
                name="unique_primary_organization_per_datasource"
            )
        ]

    def clean(self):
        """
        ES:
        Validaciones del modelo:

        - Asegura que solo exista una organización principal por DataSource.
        - Mantiene coherencia entre relaciones organizacionales y navegación principal.

        Nota de diseño:
        El modelo permite múltiples organizaciones por flexibilidad, pero el uso
        recomendado es mantener una organización principal clara y pocas relaciones
        complementarias.

        EN:
        Model validation logic:
        Ensures that only one primary organization exists per DataSource.
        """
        super().clean()

        if self.is_primary:
            qs = self.__class__.objects.filter(
                datasource=self.datasource,
                is_primary=True
            ).exclude(pk=self.pk)

            if qs.exists():
                raise ValidationError(
                    "Ya existe una organización principal para este DataSource."
                )

    def save(self, *args, **kwargs):
        """
        ES:
        Ejecuta validaciones antes de guardar.

        EN:
        Runs model validation before saving.
        """
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.datasource} - {self.organization} ({self.relation_type})"

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - la relación explícita entre un DataSource y una Organization
        - ownership o vínculo institucional del activo
        - una capa de contexto organizacional del dato

    ✔ Regla de persistencia:
        - solo se guarda la organización asignada directamente
        - no se persisten padres ni ancestros de forma redundante

    ✔ Regla de lectura:
        - la jerarquía organizacional se resuelve en consulta
        - si una organización tiene padres, estos pueden considerarse
          organizaciones efectivas del DataSource sin duplicar filas

    ✔ Permite:
        - múltiples organizaciones por DataSource
        - una organización principal
        - distintos tipos de relación

    ✔ Uso recomendado:
        - 1 organización principal
        - pocas relaciones complementarias bien justificadas

    ✔ Ejemplo:

        Organización:
            Empresa
                └── Gerencia Comercial
                    └── Subgerencia CRM

        DataSource:
            "Base Clientes CRM"

        Relación persistida:
            - Subgerencia CRM / OWNER / is_primary=True

        Relación efectiva en lectura:
            - Subgerencia CRM
            - Gerencia Comercial
            - Empresa

    ✔ Diferencia conceptual:

        Organization = quién está vinculado institucionalmente al activo
        DataDomain = de qué trata el dato
        Classification = cómo es el dato
        Tag = etiqueta libre

    ✔ Nota importante:
        El modelo no obliga a que siempre exista una organización principal,
        pero la recomienda como buena práctica.

    ✔ Posibles mejoras futuras:
        - limitar cantidad máxima de organizaciones por configuración
        - exigir organización principal según política institucional
        - agregar vigencia (from/to)
        - agregar observaciones por vínculo
        - agregar usuario que creó la relación

    =========================
    """
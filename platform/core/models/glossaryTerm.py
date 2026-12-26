from django.db import models
from django.utils.text import slugify


class GlossaryTerm(models.Model):
    """
    Representa un término de negocio definido dentro de un glosario.

    Un término describe el significado formal de un concepto utilizado por la
    organización. La propiedad, dominio, organización y visibilidad se heredan
    conceptualmente desde el Glossary al que pertenece.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        DELETED = "DELETED", "Eliminado"
        DRAFT = "DRAFT", "Borrador"

    glossary = models.ForeignKey(
        "Glossary",
        on_delete=models.CASCADE,
        related_name="terms",
    )

    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="children",
        help_text="Permite jerarquía de términos.",
    )

    name = models.CharField(
        max_length=255,
        help_text="Nombre del término. Ej: Cliente Activo.",
    )

    code = models.CharField(
        max_length=150,
        unique=True,
        blank=True,
        help_text=(
            "Código único del término. Si no se especifica, se genera "
            "automáticamente con glossary_id y name separados por guion bajo."
        ),
    )

    definition = models.TextField(
        help_text="Definición formal del término.",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    class Meta:
        unique_together = ("glossary", "name")
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.code:
            glossary_part = self.glossary_id or "glossary"
            name_part = slugify(self.name).replace("-", "_")
            self.code = f"{glossary_part}_{name_part}"

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


"""
## Uso e importancia de GlossaryTerm

El modelo `GlossaryTerm` representa una unidad semántica dentro del sistema: un concepto de negocio definido de manera formal y controlada.

Un término de glosario permite estandarizar el lenguaje utilizado en la organización, evitando ambigüedades y asegurando que todos los usuarios interpreten los datos de la misma forma.

Permite responder preguntas como:

- ¿Qué significa exactamente este concepto?
- ¿Cuál es la definición oficial?
- ¿Quién es responsable de este término? No, por que estaria en glossary 
- ¿En qué contexto o dominio se utiliza? No, por que estaria en glossary
- ¿Qué activos de datos usan o representan este concepto? Se ve en glossary

En RL Catalog, `GlossaryTerm` es la pieza fundamental de la alfabetización de datos. A diferencia de los `DataSource`, que representan activos técnicos, los términos representan el significado del negocio detrás de esos datos.

Ejemplos de términos:

- Cliente Activo
- Elector Habilitado
- Ingreso Devengado
- Sufragio Válido
- Fecha de Corte

Cada término puede:

- Tener una definición formal (obligatoria)
- Incluir descripción adicional o ejemplos
- Estar asociado a un dominio
- Tener un responsable (Data Steward)
- Relacionarse con múltiples DataSources

GlossaryTerm representa una unidad semántica simple dentro de un Glossary.

Debe contener solo:
- glossary
- parent
- name
- code
- definition
- status

No debe contener:
- domain
- domains
- owner
- organization
- visibility_level
- is_public
- description

Motivo:
La responsabilidad, dominio, visibilidad y contexto institucional pertenecen al Glossary.
GlossaryTerm solo define el significado formal de un concepto dentro de ese glosario.

Relación conceptual:
DataSource   → qué datos existen
DataDomain   → dónde pertenecen
Glossary     → contexto, dominio, ownership y visibilidad
GlossaryTerm → qué significa cada concepto
"""
from django.conf import settings
from django.db import models


class Glossary(models.Model):
    """
    ES:
    Representa un glosario de términos de negocio.

    Un glosario agrupa términos relacionados bajo un contexto semántico común.
    Puede asociarse a múltiples dominios y múltiples organizaciones, porque un
    mismo lenguaje de negocio puede ser transversal a varias áreas de la
    institución.

    EN:
    Represents a business glossary.

    A glossary groups related business terms under a shared semantic context.
    It can be associated with multiple domains and organizations.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        DELETED = "DELETED", "Eliminado"
        DRAFT = "DRAFT", "Borrador"

    name = models.CharField(
        max_length=255,
        unique=True,
        help_text="Nombre del glosario. Ej: Glosario Electoral.",
    )

    code = models.CharField(
        max_length=50,
        unique=True,
        help_text="Código único del glosario. Ej: GLOS_ELEC.",
    )

    description = models.TextField(
        blank=True,
        null=True,
        help_text="Descripción del propósito del glosario.",
    )

    domains = models.ManyToManyField(
        "core.DataDomain",
        related_name="glossaries",
        blank=True,
        help_text="Dominios asociados al glosario.",
    )

    organizations = models.ManyToManyField(
        "core.Organization",
        related_name="glossaries",
        blank=True,
        help_text="Organizaciones asociadas al glosario.",
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="owned_glossaries",
        help_text="Responsable principal del glosario.",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    visibility_level = models.ForeignKey(
        "core.VisibilityLevel",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="glossaries",
        help_text=(
            "Nivel de visibilidad base del glosario. "
            "Define quién puede descubrir o ver este glosario antes de aplicar "
            "permisos explícitos mediante AccessGrant."
        ),
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Glosario"
        verbose_name_plural = "Glosarios"

    def get_access_grants(self):
        """
        ES:
        Retorna los permisos explícitos activos asociados a este glosario.

        Se utiliza principalmente cuando visibility_level representa un acceso
        restringido, donde la visibilidad depende de usuarios, grupos u otras
        reglas explícitas de acceso.

        EN:
        Returns active explicit access grants associated with this glossary.
        """
        from core.models import AccessGrant

        return AccessGrant.objects.filter(
            target_type=AccessGrant.TargetType.GLOSSARY,
            target_id=self.id,
            is_active=True,
        )

    def __str__(self):
        return self.name


"""
## Uso, importancia y motivo de Glossary

El modelo `Glossary` representa un conjunto organizado de términos de negocio
utilizados dentro de la organización.

Su propósito es centralizar definiciones oficiales, evitar ambigüedades y
apoyar la alfabetización de datos. Mientras los activos técnicos explican qué
datos existen, el glosario explica qué significan esos datos para la
institución.

---

## ¿Por qué es importante?

Un glosario permite que distintas áreas usen un lenguaje común.

Sin un glosario, conceptos como "cliente activo", "elector habilitado",
"ingreso devengado", "fecha de corte" o "sufragio válido" pueden ser
interpretados de forma distinta por cada equipo, sistema o reporte.

Esto genera problemas como:

- Definiciones duplicadas o contradictorias.
- Reportes que usan el mismo término con criterios distintos.
- Dificultad para incorporar nuevos usuarios al conocimiento institucional.
- Baja confianza en los datos.
- Problemas de trazabilidad semántica.
- Dependencia excesiva de conocimiento informal.

El glosario reduce estos problemas al definir una fuente común de significado.

---

## Motivo del diseño

`Glossary` concentra el contexto institucional del lenguaje de negocio.

Por eso incluye:

- `domains`: porque un glosario puede cruzar varios dominios de datos.
- `organizations`: porque puede ser usado o gobernado por más de una unidad.
- `owner`: porque debe existir un responsable principal del glosario.
- `visibility_level`: porque no todos los glosarios deben ser visibles para todos.
- `status`: porque el ciclo de vida debe controlarse sin eliminar físicamente registros.

La decisión de permitir múltiples dominios y múltiples organizaciones evita
duplicar glosarios cuando un mismo vocabulario es compartido por distintas
áreas.

Ejemplo:

Un "Glosario Electoral" podría estar asociado a:

- Dominio Electoral
- Dominio Geográfico
- Dominio Ciudadanía

Y a organizaciones como:

- Unidad de Datos
- Unidad Electoral
- Unidad de Cartografía

---

## Relación con GlossaryTerm

`Glossary` define el contexto, propiedad, visibilidad y alcance.

`GlossaryTerm` define cada concepto individual dentro de ese contexto.

Por este motivo, `GlossaryTerm` no debería repetir campos como:

- domain
- organization
- owner
- visibility_level

Estos pertenecen al glosario, no al término individual.

---

## Ciclo de vida

El campo `status` permite controlar el ciclo de vida del glosario:

- `DRAFT`: glosario en construcción.
- `ACTIVE`: glosario disponible y vigente.
- `INACTIVE`: glosario pausado, oculto o no vigente temporalmente.
- `DELETED`: glosario eliminado lógicamente.

El borrado debe ser lógico, usando `status=DELETED`, para conservar
trazabilidad histórica y evitar pérdida de información relacionada.

---

## Ejemplos de glosarios

- Glosario Institucional
- Glosario Electoral
- Glosario Técnico
- Glosario Financiero
- Glosario de Calidad de Datos
- Glosario de Interoperabilidad
- Glosario de Reportería

---

## Relación conceptual

```text
DataSource    → qué datos existen
DataDomain    → dónde pertenecen los datos
Organization  → quién gobierna o participa
Glossary      → contexto semántico, visibilidad y ownership
GlossaryTerm  → qué significa cada concepto
````

---

## Insight final

`Glossary` transforma el catálogo desde una lista de activos técnicos hacia una
plataforma de comprensión institucional.

Es la capa que permite que usuarios técnicos, analistas, responsables de negocio
y nuevos integrantes compartan una misma interpretación de los conceptos
críticos de la organización.
"""

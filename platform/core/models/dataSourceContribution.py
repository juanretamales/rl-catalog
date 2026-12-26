from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

class DataSourceContribution(models.Model):
    """
    ES:
    Representa un registro histórico de contribución realizado por un usuario
    sobre un DataSource.

    Este modelo documenta quién contribuyó a un activo de datos y en qué rol
    de contribución, dejando constancia de una participación concreta ya realizada.

    Su propósito es soportar:
        - trazabilidad de autoría y colaboración
        - búsqueda por contribuyentes
        - identificación de mantenedores históricos
        - contexto sobre quién participó en el ciclo de vida del activo

    A diferencia de DataSourceResponsibilityAssignment:
        - no representa una asignación vigente
        - no implica accountability formal
        - no requiere vigencia, revocación ni estado
        - representa un hecho histórico, no una relación activa

    Ejemplos:
        - usuario que creó el contenido inicial del DataSource
        - usuario que lo mantuvo o actualizó
        - usuario que lo revisó
        - usuario que auditó o documentó el activo

    ContributionRole responde a:
        👉 ¿Cómo contribuyó esta persona al DataSource?

    Este modelo responde a:
        👉 ¿Quién contribuyó, cómo y cuándo?

    EN:
    Represents a historical record of a user's contribution to a DataSource.

    Unlike a responsibility assignment, this model captures a contribution event,
    not an active accountability relationship.
    """

    datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="contributions",
        help_text=(
            "DataSource sobre el cual se registró la contribución."
        )
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="datasource_contributions",
        help_text=(
            "Usuario que realizó la contribución sobre el DataSource."
        )
    )

    role = models.ForeignKey(
        "core.ContributionRole",
        on_delete=models.PROTECT,
        related_name="contributions",
        help_text=(
            "Rol de contribución ejercido por el usuario. "
            "Ejemplo: Author, Maintainer, Reviewer, Auditor."
        )
    )

    contributed_at = models.DateTimeField(
        default=timezone.now,
        help_text=(
            "Fecha y hora en que se realizó la contribución. "
            "Representa el momento del hecho histórico."
        )
    )

    reference_url = models.URLField(
        blank=True,
        help_text=(
            "Enlace opcional a una evidencia o fuente de la contribución, "
            "como un PR, commit, documento, ticket o repositorio."
        )
    )

    note = models.TextField(
        blank=True,
        help_text=(
            "Nota adicional sobre la contribución, para entregar contexto "
            "o detalles relevantes."
        )
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_datasource_contributions",
        help_text=(
            "Usuario que registró esta contribución en el sistema. "
            "Puede coincidir o no con el usuario que realizó la contribución."
        )
    )

    created_at = models.DateTimeField(
        default=timezone.now,
        help_text=(
            "Fecha y hora en que se registró este hecho histórico en el sistema."
        )
    )

    class Meta:
        indexes = [
            models.Index(fields=["datasource", "role"]),
            models.Index(fields=["user", "role"]),
            models.Index(fields=["contributed_at"]),
        ]

    def __str__(self):
        return f"{self.datasource} - {self.user} - {self.role}"

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - contribuciones históricas sobre un DataSource
        - participación concreta de usuarios
        - trazabilidad de autoría, mantenimiento y revisión

    ✔ Se usa para:
        - saber quién participó en el activo
        - buscar autores, mantenedores o revisores
        - enriquecer el contexto histórico del DataSource
        - apoyar soporte y transferencia de conocimiento

    ✔ Diferencia conceptual:

        ContributionRole = tipo de contribución
        DataSourceContribution = contribución concreta e histórica
        GovernanceRole = responsabilidad formal
        DataSourceResponsibilityAssignment = asignación vigente o histórica de responsabilidad

    ✔ Este modelo NO representa:
        - responsabilidad institucional
        - permiso técnico
        - acceso vigente
        - asignaciones activas

    ✔ No tiene:
        - status
        - vigencia
        - revocación

      porque una contribución es un hecho histórico, no una asignación activa.

    ✔ Ejemplo:

        DataSource: "Base Clientes CRM"

        Contribuciones:
            - Juan Pérez / Author / 2026-01-10
            - María Soto / Maintainer / 2026-02-15
            - Pedro Rojas / Reviewer / 2026-03-01

    ✔ Nota sobre created_by:
        Permite distinguir entre:
            - quien realmente contribuyó
            - quien registró la contribución en el catálogo

    ✔ Posibles mejoras futuras:
        - agregar tipo de evidencia estructurada
        - relacionar con Artifact, PR o commit interno
        - evitar duplicados exactos con restricciones adicionales
        - agregar organization opcional si quieres trazabilidad institucional

    =========================
    """
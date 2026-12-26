from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class ContributionRole(models.Model):
    """
    ES:
    Representa un rol de contribución sobre un activo de datos.

    Este modelo define roles asociados a la creación, mantenimiento,
    revisión o auditoría de un DataSource, sin implicar responsabilidad
    institucional (accountability) ni permisos técnicos.

    Ejemplos de roles de contribución:
        - Author (autor)
        - Maintainer (mantenedor)
        - Reviewer (revisor)
        - Auditor
        - Editor

    Su propósito es:
        - registrar quién participó en el ciclo de vida del dato
        - reconocer contribuciones
        - mejorar trazabilidad de cambios
        - diferenciar colaboración de responsabilidad formal

    A diferencia de:
        - GovernanceRole → define responsabilidad (quién responde)
        - Permission / Access → define acceso técnico (quién puede hacer qué)
        - Organization → representa unidad organizacional

    ContributionRole responde a:
        👉 ¿Quién contribuyó a este DataSource y en qué rol?

    EN:
    Represents a contribution role related to authorship,
    maintenance, or review of a DataSource.

    It does not imply accountability or system permissions.
    """

    code = models.CharField(
        max_length=50,
        unique=True,
        help_text=(
            "Código único del rol de contribución. "
            "Ejemplo: AUTHOR, MAINTAINER, REVIEWER, AUDITOR."
        )
    )

    name = models.CharField(
        max_length=120,
        help_text=(
            "Nombre legible del rol de contribución. "
            "Ejemplo: Author, Maintainer, Reviewer."
        )
    )

    description = models.TextField(
        blank=True,
        help_text=(
            "Descripción del rol de contribución, incluyendo tipo de participación "
            "y alcance dentro del ciclo de vida del DataSource."
        )
    )

    def __str__(self):
        return self.name

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - roles de contribución sobre datos
        - participación en el ciclo de vida del activo

    ✔ Se usa para:
        - registrar autores y colaboradores
        - documentar mantenimiento y revisiones
        - auditar participación histórica
        - enriquecer trazabilidad del catálogo

    ✔ Diferencia clave:

        ContributionRole = quién contribuye
        GovernanceRole   = quién responde (accountability)
        Permission       = quién tiene acceso

    ✔ Ejemplo:

        DataSource: "Base Clientes CRM"

        Contribuciones:
            - Juan Pérez → Author
            - María Soto → Maintainer
            - Pedro Rojas → Reviewer

    ✔ Nota importante:

        Este modelo NO implica:
            - permisos de acceso
            - responsabilidad formal
            - autoridad sobre el dato

        Solo representa contribución.

    ✔ Modelo complementario esperado:

        DataSourceContribution(models.Model):
            - datasource
            - user
            - contribution_role
            - fechas / historial

    ✔ Recomendación:

        Mantener este catálogo relativamente controlado,
        evitando que crezca desordenadamente como los tags.

    ✔ Posibles mejoras futuras:
        - agrupar roles por tipo (autoría, revisión, mantenimiento)
        - agregar orden o jerarquía
        - agregar flags (ej: is_editorial, is_technical)

    =========================
    """
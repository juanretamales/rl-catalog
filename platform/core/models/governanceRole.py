from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class GovernanceRole(models.Model):
    """
    ES:
    Representa un rol de gobernanza de datos asociado a responsabilidad (accountability).

    Este modelo define roles estables y auditables que indican quién es responsable
    de un activo de datos dentro de la organización.

    Estos roles no representan permisos técnicos del sistema, sino responsabilidades
    organizacionales sobre los datos.

    Ejemplos de roles:
        - Data Owner (responsable de negocio)
        - Data Steward (responsable operativo y de calidad)
        - Data Custodian (responsable técnico / TI)
        - Security Owner / Access Approver

    Estos roles se utilizan para:
        - asignar responsabilidades sobre DataSources
        - definir accountability clara
        - soportar gobierno de datos (DAMA / MDG)
        - trazabilidad organizacional

    A diferencia de:
        - permisos → controlan acceso técnico (quién puede hacer qué)
        - Organization → representa la unidad organizacional
        - User → representa la persona
        - ArtifactRole → rol sobre procesos

    GovernanceRole responde a:
        👉 ¿Quién responde por este dato?

    EN:
    Represents a governance role focused on accountability.

    Defines who is responsible for a data asset from a business,
    operational or technical perspective.
    """

    code = models.CharField(
        max_length=50,
        unique=True,
        help_text=(
            "Código único del rol de gobernanza. Debe ser estable y usado "
            "para lógica interna. Ejemplo: DATA_OWNER, DATA_STEWARD, CUSTODIAN."
        )
    )

    name = models.CharField(
        max_length=120,
        help_text=(
            "Nombre legible del rol de gobernanza. "
            "Ejemplo: Data Owner, Data Steward, Data Custodian."
        )
    )

    description = models.TextField(
        blank=True,
        help_text=(
            "Descripción del rol de gobernanza, incluyendo responsabilidades, "
            "alcance y expectativas dentro del modelo de gobierno de datos."
        )
    )

    def __str__(self):
        return self.name

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - roles de responsabilidad sobre datos (accountability)
        - una capa de gobierno organizacional del catálogo

    ✔ Se usa para:
        - definir quién responde por un DataSource
        - asignar responsabilidades claras (owner, steward, etc.)
        - soportar auditoría y trazabilidad
        - implementar buenas prácticas DAMA / MDG

    ✔ Diferencia clave:

        GovernanceRole = responsabilidad sobre el dato
        Permission = acceso técnico al sistema
        Organization = unidad organizacional
        User = persona

    ✔ Ejemplo:

        DataSource: "Base Clientes CRM"

        Governance:
            - Data Owner → Gerencia Comercial
            - Data Steward → Equipo BI
            - Custodian → TI

    ✔ Nota importante:

        Este modelo NO asigna usuarios directamente.
        Se debe usar un modelo intermedio para relacionar:

            DataSource ↔ User ↔ GovernanceRole

    ✔ Posible modelo futuro:

        DataSourceResponsibilityAssignment(models.Model):
            - datasource
            - user
            - governance_role

    ✔ Recomendación:

        Mantener este catálogo pequeño, estable y bien definido.
        No debería crecer sin control como los tags.

    ✔ Posibles mejoras futuras:
        - agregar orden o jerarquía de roles
        - agrupar roles por tipo (negocio, técnico, seguridad)
        - agregar flags (ej: is_accountable=True)

    =========================
    """
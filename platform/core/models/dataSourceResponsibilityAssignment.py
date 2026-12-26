from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

class DataSourceResponsibilityAssignment(models.Model):
    """
    ES:
    Representa una asignación formal de responsabilidad entre un usuario y un DataSource.

    Este modelo materializa la relación de gobernanza sobre un activo de datos,
    indicando qué usuario ocupa un determinado rol de responsabilidad
    (GovernanceRole) sobre un DataSource.

    Su propósito es soportar:
        - accountability clara sobre activos de datos
        - trazabilidad histórica de asignaciones
        - vigencia temporal de responsabilidades
        - auditoría de cambios
        - evidencia documental opcional

    A diferencia de:
        - VisibilityLevel → define la política base de visibilidad del activo
        - permisos o grants → definen acceso técnico o autorización concreta
        - Organization → representa unidades organizacionales
        - GovernanceRole → define el tipo de responsabilidad
        - este modelo → asigna esa responsabilidad a una persona específica

    Responde a:
        👉 ¿Qué persona tiene qué responsabilidad sobre este DataSource y desde cuándo?

    EN:
    Represents a formal responsibility assignment between a user and a DataSource.

    It materializes data governance accountability by assigning a GovernanceRole
    to a specific user over a given DataSource, with validity and audit history.
    """

    datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="responsibility_assignments",
        help_text=(
            "DataSource sobre el cual se asigna una responsabilidad formal."
        )
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="datasource_responsibilities",
        help_text=(
            "Usuario al que se le asigna la responsabilidad sobre el DataSource."
        )
    )

    role = models.ForeignKey(
        "core.GovernanceRole",
        on_delete=models.PROTECT,
        related_name="assignments",
        help_text=(
            "Rol de gobernanza asignado al usuario sobre el DataSource. "
            "Ejemplo: Data Owner, Data Steward, Custodian."
        )
    )

    valid_from = models.DateTimeField(
        default=timezone.now,
        help_text=(
            "Fecha y hora desde la cual esta asignación de responsabilidad "
            "entra en vigencia."
        )
    )

    valid_until = models.DateTimeField(
        null=True,
        blank=True,
        help_text=(
            "Fecha y hora hasta la cual esta asignación es vigente. "
            "Si es null, se considera indefinida hasta que sea revocada."
        )
    )

    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_datasource_responsibilities",
        help_text=(
            "Usuario que realizó formalmente la asignación de la responsabilidad."
        )
    )

    assigned_at = models.DateTimeField(
        default=timezone.now,
        help_text="Fecha y hora en que se registró la asignación."
    )

    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="revoked_datasource_responsibilities",
        help_text=(
            "Usuario que revocó la asignación de responsabilidad, si aplica."
        )
    )

    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=(
            "Fecha y hora en que la asignación fue revocada. "
            "Si tiene valor, la asignación deja de estar activa."
        )
    )

    reason = models.TextField(
        blank=True,
        help_text=(
            "Motivo o contexto de la asignación o revocación. "
            "Sirve para auditoría, trazabilidad y comprensión histórica."
        )
    )

    evidence_attachment = models.ForeignKey(
        "core.DataSourceAttachment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="responsibility_evidence",
        help_text=(
            "Adjunto opcional como evidencia o respaldo de la asignación, "
            "por ejemplo una resolución, correo, acta o documento formal."
        )
    )

    class Meta:
        indexes = [
            models.Index(fields=["datasource", "role"]),
            models.Index(fields=["user", "role"]),
            models.Index(fields=["valid_until"]),
            models.Index(fields=["revoked_at"]),
            models.Index(fields=["valid_from"]),
            models.Index(
                fields=["user", "datasource"],
                condition=models.Q(revoked_at__isnull=True),
                name="idx_resp_active_user_ds",
            ),
        ]

    def is_active(self) -> bool:
        """
        ES:
        Determina si la asignación está activa al momento de la consulta.

        Regla:
        - Si fue revocada, no está activa.
        - Si expiró por valid_until, no está activa.
        - Si la fecha actual es anterior a valid_from, aún no está activa.
        - En caso contrario, está activa.

        EN:
        Returns whether the assignment is currently active.
        """
        now = timezone.now()
        if self.revoked_at is not None:
            return False
        if self.valid_until and now > self.valid_until:
            return False
        return now >= self.valid_from

    def __str__(self):
        return f"{self.datasource} - {self.user} - {self.role}"

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - una asignación formal de responsabilidad sobre un DataSource
        - accountability auditada
        - historial de gobernanza del activo

    ✔ Se usa para:
        - asignar Data Owner, Steward, Custodian, etc.
        - mantener vigencia temporal de responsabilidades
        - auditar quién asignó o revocó
        - conservar trazabilidad histórica

    ✔ Diferencia conceptual:

        GovernanceRole = tipo de responsabilidad
        User = persona
        DataSourceResponsibilityAssignment = asignación concreta de esa responsabilidad

    ✔ Ejemplo:

        DataSource: "Base Clientes CRM"

        Asignaciones:
            - Juan Pérez / Data Owner / vigente desde 2026-01-01
            - María Soto / Data Steward / vigente desde 2026-02-01

    ✔ Regla importante:
        Este modelo representa responsabilidad, no acceso técnico.
        Dependiendo del VisibilityLevel, ciertas responsabilidades podrían
        considerarse como sujetos con acceso, pero eso debe resolverse en otra capa.

    ✔ Historial:
        - no se sobreescribe una asignación vieja
        - se puede revocar y conservar trazabilidad
        - permite auditoría completa del gobierno del activo

    ✔ Posibles mejoras futuras:
        - agregar estado explícito además de fechas
        - validar solapamientos por datasource/user/role
        - restringir unicidad de roles “únicos” (ej: un solo Data Owner activo)
        - soportar asignaciones a Organization además de User
        - agregar observaciones estructuradas o tipo de evidencia

    =========================
    """
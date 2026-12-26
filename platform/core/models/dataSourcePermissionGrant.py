from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

class DataSourcePermissionGrant(models.Model):
    """
    ES:
    Representa la concesión explícita de un permiso a un usuario sobre un DataSource.
    = permiso concedido sobre el sistema/fuente/dato real
    = útil para trazabilidad de acceso técnico, lineage de permisos o evidencia operativa

    Este modelo materializa autorizaciones concretas de acceso sobre activos de datos,
    separando claramente:

        - visibilidad base del activo (VisibilityLevel)
        - responsabilidad sobre el activo (GovernanceRole / ResponsibilityAssignment)
        - permiso efectivo otorgado a un sujeto específico (este modelo)

    Su propósito es soportar:
        - control de acceso explícito
        - vigencia temporal de permisos
        - auditoría de concesión y cambios
        - evidencia documental opcional
        - trazabilidad de expiración, revocación o deshabilitación

    Este modelo responde a:
        👉 ¿Qué permiso tiene este usuario sobre este DataSource y en qué condiciones?

    A diferencia de:
        - VisibilityLevel → define la política base de visibilidad
        - DataSourceResponsibilityAssignment → define responsabilidad formal
        - DataSourceContribution → define participación histórica

    DataSourcePermissionGrant define:
        👉 una autorización concreta y auditable

    EN:
    Represents an explicit permission grant assigned to a user over a DataSource.
    """

    class Status(models.TextChoices):
        """
        ES:
        Estado administrativo del grant de permiso.

        ACTIVE:
            El grant está habilitado administrativamente y puede estar vigente.

        DISABLED:
            El grant fue deshabilitado temporalmente.

        EXPIRED:
            El grant expiró y fue marcado explícitamente como expirado, ya sea
            automática o manualmente.

        REVOKED:
            El grant fue revocado manualmente antes o independiente de su expiración natural.

        DELETED:
            Borrado lógico. No debería usarse normalmente en evaluaciones activas.

        Nota:
        La efectividad real del permiso también depende de valid_from y valid_until.
        Un grant puede haber vencido por fecha y aún no haber sido sincronizado
        administrativamente a EXPIRED.

        EN:
        Administrative state of the permission grant.
        """
        ACTIVE = "ACTIVE", "Activo"
        DISABLED = "DISABLED", "Deshabilitado"
        EXPIRED = "EXPIRED", "Expirado"
        REVOKED = "REVOKED", "Revocado"
        DELETED = "DELETED", "Eliminado"

    class Permission(models.TextChoices):
        """
        ES:
        Tipo de permiso concedido sobre el DataSource.

        READ:
            Permite lectura o visualización del activo.

        WRITE:
            Permite edición o modificación del activo o su metadata,
            según la política del sistema.

        ADMIN:
            Permite administración del activo, incluyendo gestión
            de permisos o configuraciones relacionadas.

        EN:
        Permission type granted over the DataSource.
        """
        READ = "READ", "Lectura"
        WRITE = "WRITE", "Escritura"
        ADMIN = "ADMIN", "Administración"

    datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="permission_grants",
        help_text=(
            "DataSource sobre el cual se concede el permiso."
        )
    )

    subject_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="datasource_permission_grants",
        null=True,
        blank=True,
        help_text=(
            "Usuario al que se le concede el permiso. "
            "Debe ser excluyente con subject_group."
        )
    )

    subject_group = models.ForeignKey(
        "core.AccessGroup",
        on_delete=models.CASCADE,
        related_name="datasource_permission_grants",
        null=True,
        blank=True,
        help_text=(
            "Grupo al que se le concede el permiso. "
            "Debe ser excluyente con subject_user."
        )
    )

    permission = models.CharField(
        max_length=16,
        choices=Permission.choices,
        default=Permission.READ,
        help_text=(
            "Permiso concedido sobre el DataSource. "
            "Ejemplo: lectura, escritura o administración."
        )
    )

    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text=(
            "Estado administrativo actual del grant. "
            "No equivale por sí solo a vigencia efectiva."
        )
    )

    valid_from = models.DateTimeField(
        default=timezone.now,
        help_text=(
            "Fecha y hora desde la cual este permiso comienza a ser vigente."
        )
    )

    valid_until = models.DateTimeField(
        null=True,
        blank=True,
        help_text=(
            "Fecha y hora hasta la cual este permiso es vigente. "
            "Si es null, se considera indefinido hasta cambio de estado o revocación."
        )
    )

    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_datasource_permissions",
        help_text=(
            "Usuario que concedió formalmente el permiso."
        )
    )

    granted_at = models.DateTimeField(
        default=timezone.now,
        help_text="Fecha y hora en que se registró la concesión del permiso."
    )

    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="changed_datasource_permissions",
        help_text=(
            "Último usuario que modificó el grant, incluyendo cambios de estado, "
            "vigencia u otros ajustes administrativos."
        )
    )

    changed_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha y hora de la última modificación del grant."
    )

    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="revoked_datasource_permissions",
        help_text=(
            "Usuario que revocó manualmente el grant, si aplica."
        )
    )

    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=(
            "Fecha y hora en que el grant fue revocado manualmente."
        )
    )

    expired_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=(
            "Fecha y hora en que el grant fue marcado administrativamente como expirado, "
            "ya sea de forma automática o manual."
        )
    )

    reason = models.TextField(
        blank=True,
        help_text=(
            "Motivo de la concesión, modificación, expiración o revocación del permiso. "
            "Sirve para auditoría y contexto histórico."
        )
    )

    evidence_attachment = models.ForeignKey(
        "core.DataSourceAttachment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="permission_grants_evidence",
        help_text=(
            "Adjunto opcional como evidencia o respaldo del grant, por ejemplo "
            "aprobación formal, correo, ticket o resolución."
        )
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["datasource", "subject_user", "permission"],
                condition=models.Q(status="ACTIVE") & models.Q(subject_user__isnull=False),
                name="uniq_active_grant_per_datasource_subject_user_permission",
            ),
            models.UniqueConstraint(
                fields=["datasource", "subject_group", "permission"],
                condition=models.Q(status="ACTIVE") & models.Q(subject_group__isnull=False),
                name="uniq_active_grant_per_datasource_subject_group_permission",
            )
        ]
        indexes = [
            models.Index(fields=["datasource", "status"]),
            models.Index(fields=["subject_user", "status"]),
            models.Index(fields=["subject_group", "status"]),
            models.Index(fields=["valid_until"]),
            models.Index(fields=["valid_from"]),
            models.Index(fields=["revoked_at"]),
            models.Index(fields=["expired_at"]),
            models.Index(
                fields=["subject_user", "datasource"],
                condition=models.Q(status="ACTIVE", subject_user__isnull=False),
                name="idx_grant_active_user_ds",
            ),
            models.Index(
                fields=["subject_group", "datasource"],
                condition=models.Q(status="ACTIVE", subject_group__isnull=False),
                name="idx_grant_active_grp_ds",
            ),
        ]

    def clean(self):
        """
        ES:
        Validaciones del modelo:
        - subject_user y subject_group son mutuamente excluyentes y debe haber exactamente uno.
        - valid_until no puede ser menor que valid_from
        - si status = REVOKED, se recomienda revoked_at
        - si status = EXPIRED, se recomienda expired_at
        - si status = ACTIVE, no debería tener revoked_at
        """
        super().clean()

        has_user = self.subject_user is not None
        has_group = self.subject_group is not None

        if has_user and has_group:
            raise ValidationError("Debe especificar subject_user o subject_group, pero no ambos.")
        if not has_user and not has_group:
            raise ValidationError("Debe especificar un subject_user o un subject_group.")

        if self.valid_until and self.valid_until < self.valid_from:
            raise ValidationError(
                {"valid_until": "valid_until no puede ser anterior a valid_from."}
            )

        if self.status == self.Status.REVOKED and not self.revoked_at:
            raise ValidationError(
                {"revoked_at": "Si el estado es REVOKED, debe indicar revoked_at."}
            )

        if self.status == self.Status.EXPIRED and not self.expired_at:
            raise ValidationError(
                {"expired_at": "Si el estado es EXPIRED, debe indicar expired_at."}
            )

        if self.status == self.Status.ACTIVE and self.revoked_at:
            raise ValidationError(
                {"revoked_at": "Un grant ACTIVE no debe tener revoked_at."}
            )

    @property
    def is_currently_effective(self) -> bool:
        """
        ES:
        Indica si el permiso es actualmente efectivo.

        Regla:
        - Debe estar en estado ACTIVE
        - Debe haber comenzado su vigencia (valid_from <= ahora)
        - No debe haber expirado por valid_until

        Nota:
        Un grant puede estar administrativamente ACTIVE pero no ser efectivo
        si aún no inicia su vigencia o si ya expiró por fecha.

        EN:
        Returns whether the grant is currently effective.
        """
        now = timezone.now()

        if self.status != self.Status.ACTIVE:
            return False

        if now < self.valid_from:
            return False

        if self.valid_until and now > self.valid_until:
            return False

        return True

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        subject = self.subject_user if self.subject_user else self.subject_group
        return f"{self.datasource} - {subject} - {self.permission}"

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - permisos explícitos sobre un DataSource
        - control de acceso auditable
        - autorizaciones concretas por usuario

    ✔ Se usa para:
        - conceder lectura, escritura o administración
        - limitar acceso en escenarios restringidos
        - complementar VisibilityLevel
        - documentar quién otorgó el permiso y por qué

    ✔ Diferencia conceptual:

        VisibilityLevel = política base de visibilidad
        GovernanceRole = responsabilidad sobre el activo
        DataSourcePermissionGrant = permiso explícito sobre el activo

    ✔ Regla importante:
        Un grant ACTIVE no necesariamente está vigente de hecho.
        La efectividad real depende de:
            - status
            - valid_from
            - valid_until

    ✔ Expiración:
        La expiración puede resolverse de dos maneras:
            - lógica, usando valid_until
            - administrativa, actualizando el estado a EXPIRED

        Esto permite trazabilidad y reporting más claro sobre permisos vencidos.

    ✔ Revocación:
        REVOKED se usa para una decisión explícita de retirar el permiso,
        distinta de una expiración natural por fecha.

    ✔ Ejemplo:

        DataSource: "Base Clientes CRM"
        Subject: "jperez"
        Permission: READ
        Status: ACTIVE
        valid_from: 2026-04-01
        valid_until: 2026-06-30

        → el permiso solo es efectivo dentro de esa ventana temporal

    ✔ Alcance actual:
        Este modelo usa como subject únicamente User.
        A futuro podría ampliarse para soportar:
            - grupos
            - organizaciones
            - sujetos compuestos

    ✔ Posibles mejoras futuras:
        - soportar grants derivados de solicitudes aprobadas
        - definir herencia de permisos (ej: ADMIN incluye WRITE/READ)
        - agregar tipo de subject más genérico
        - separar historial de cambios si necesitas auditoría más fina

    =========================
    """
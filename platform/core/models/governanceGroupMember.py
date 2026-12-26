from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone


class GovernanceGroupMemberQuerySet(models.QuerySet):
    """QuerySet personalizado para consultar membresías activas de gobernanza."""

    def active(self, at=None):
        """
        Retorna membresías vigentes en el instante indicado (por defecto ahora):
        - Grupo en estado ACTIVE
        - No revocadas (revoked_at is null)
        - Dentro de la ventana [valid_from, valid_until]
        """
        now = at or timezone.now()
        return self.filter(
            group__status="ACTIVE",
            revoked_at__isnull=True,
            valid_from__lte=now,
        ).filter(Q(valid_until__isnull=True) | Q(valid_until__gte=now))


class GovernanceGroupMember(models.Model):
    """
    ES:
    Representa la membresía temporal y auditable de un usuario dentro de un
    GovernanceGroup (comité DAMA), con soporte para rol asignado y presidencia
    (chair) para flujos de aprobación y gobernanza.

    EN:
    Represents a time-bound, auditable user membership in a GovernanceGroup,
    optionally linked to a GovernanceRole and chair designation.
    """

    group = models.ForeignKey(
        "core.GovernanceGroup",
        on_delete=models.CASCADE,
        related_name="members",
        help_text="Comité o grupo de gobernanza al que pertenece el usuario.",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="governance_group_memberships",
        help_text="Usuario miembro del comité de gobernanza.",
    )
    role = models.ForeignKey(
        "core.GovernanceRole",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="group_memberships",
        help_text="Rol de gobernanza que ejerce el miembro dentro del comité.",
    )
    is_chair = models.BooleanField(
        default=False,
        help_text="Indica si el miembro preside el comité y puede aprobar solicitudes.",
    )
    valid_from = models.DateTimeField(
        default=timezone.now,
        help_text="Fecha y hora de inicio de vigencia de la membresía.",
    )
    valid_until = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha y hora de término de vigencia (null = indefinida).",
    )
    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha y hora en que la membresía fue revocada manualmente.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = GovernanceGroupMemberQuerySet.as_manager()

    class Meta:
        ordering = ["-is_chair", "created_at"]
        indexes = [
            models.Index(fields=["group", "user"]),
            models.Index(fields=["revoked_at"]),
            models.Index(fields=["valid_until"]),
        ]

    def clean(self):
        super().clean()
        if self.valid_until and self.valid_until < self.valid_from:
            raise ValidationError(
                {"valid_until": "valid_until no puede ser anterior a valid_from."}
            )

    @property
    def is_active(self) -> bool:
        now = timezone.now()
        if self.group.status != "ACTIVE":
            return False
        if self.revoked_at is not None:
            return False
        if now < self.valid_from:
            return False
        if self.valid_until and now > self.valid_until:
            return False
        return True

    def __str__(self):
        chair_tag = " [Chair]" if self.is_chair else ""
        return f"{self.user} @ {self.group}{chair_tag}"

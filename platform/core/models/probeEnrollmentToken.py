from django.conf import settings
from django.db import models
from django.utils import timezone


class ProbeEnrollmentToken(models.Model):
    """
    ES:
    Token efímero de un solo uso emitido desde RL Catalog para vincular
    (enroll) un agente RL Probe mediante criptografía asimétrica Ed25519.
    Solo persiste el hash SHA-256 del token plano y mantiene trazabilidad de
    emisión, expiración, revocación y nodo vinculado.

    EN:
    Short-lived single-use token issued by RL Catalog to enroll a
    RL Probe agent using Ed25519 asymmetric cryptography.
    Only the SHA-256 digest of the raw token is persisted, along with audit
    metadata for issuer, expiration, revocation, and enrolled node.
    """

    token_hash = models.CharField(
        max_length=64,
        unique=True,
        help_text="Hash SHA-256 hexadecimal del token de enrollment.",
    )

    label = models.CharField(
        max_length=255,
        blank=True,
        default="",
        help_text="Descripción opcional para identificar el propósito del token.",
    )

    expires_at = models.DateTimeField(
        help_text="Fecha y hora límite en que el token puede ser consumido.",
    )

    used_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Marca temporal en que el token fue consumido atómicamente.",
    )

    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Marca temporal en que el token fue revocado manualmente.",
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="probe_enrollment_tokens",
        help_text="Usuario administrador que generó el token.",
    )

    enrolled_node = models.ForeignKey(
        "core.RLProbeNode",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="enrollment_tokens",
        help_text="Nodo Probe que quedó vinculado al consumir este token.",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["token_hash"]),
            models.Index(fields=["expires_at"]),
        ]

    @property
    def is_expired(self) -> bool:
        return self.expires_at <= timezone.now()

    @property
    def is_used(self) -> bool:
        return self.used_at is not None

    @property
    def is_revoked(self) -> bool:
        return self.revoked_at is not None

    @property
    def is_valid(self) -> bool:
        return not self.is_used and not self.is_revoked and not self.is_expired

    def __str__(self) -> str:
        prefix = self.token_hash[:10]
        return f"ProbeEnrollmentToken({prefix}..., label={self.label!r})"

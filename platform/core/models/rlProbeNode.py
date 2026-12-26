from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class RLProbeNode(models.Model):
    """
    ES:
    Representa un agente de RL Probe instalado cerca de las fuentes de datos.
    Almacena la configuración de conexión (URL e IDs), pero delega la gestión de 
    secretos a las variables de entorno (RL_PROBE_SECRETS) por razones de seguridad.
    
    EN:
    Represents a RL Probe agent installed near data sources.
    Stores connection config (URL and IDs), but delegates secret management
    to environment variables (RL_PROBE_SECRETS) for security reasons.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        INACTIVE = "INACTIVE", "Inactivo"
        ERROR = "ERROR", "Error de conexión"

    class AuthMode(models.TextChoices):
        HMAC_SHA256 = "HMAC_SHA256", "HMAC-SHA256"
        ED25519 = "ED25519", "Ed25519"
        MTLS = "MTLS", "mTLS (X.509)"

    class KeyStatus(models.TextChoices):
        ACTIVE = "ACTIVE", "Activa"
        GRACE = "GRACE", "En Gracia"
        REVOKED = "REVOKED", "Revocada"
        EXPIRED = "EXPIRED", "Expirada"

    code = models.SlugField(
        max_length=100,
        unique=True,
        help_text="Código único y legible del nodo Probe (ej. probe-finanzas-01)."
    )

    name = models.CharField(
        max_length=255,
        help_text="Nombre descriptivo del nodo."
    )

    base_url = models.URLField(
        max_length=500,
        help_text="URL base donde el Probe atiende peticiones (ej. http://10.0.0.15:8080)."
    )

    probe_id = models.CharField(
        max_length=100,
        help_text="Identificador configurado en el YAML local del Probe (probe.id)."
    )

    key_id = models.CharField(
        max_length=100,
        help_text="Identificador de la llave de firma configurada en el Probe."
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text="Estado operativo del nodo."
    )

    auth_mode = models.CharField(
        max_length=20,
        choices=AuthMode.choices,
        default=AuthMode.HMAC_SHA256,
        help_text="Modo de autenticación criptográfica del Probe."
    )

    probe_public_key = models.TextField(
        blank=True,
        default="",
        help_text="Clave pública Ed25519 del Probe (hex) o certificado público."
    )

    key_status = models.CharField(
        max_length=20,
        choices=KeyStatus.choices,
        default=KeyStatus.ACTIVE,
        help_text="Estado de la llave criptográfica actual del Probe."
    )

    key_expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha de expiración de la llave criptográfica actual."
    )

    last_seen_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Último contacto autenticado del Probe."
    )

    probe_version = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Versión reportada por el agente rl-probe."
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_probes",
        help_text="Usuario que registró el Probe.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"

import secrets
from django.conf import settings
from django.db import models


class PublicShareLink(models.Model):
    """
    ES:
    Permite compartir un activo del catálogo mediante un enlace público único,
    sin necesidad de modificar su VisibilityLevel.

    Este mecanismo es **excepcional y controlado**, pensado para:
        - Compartir temporalmente un DataSource o recurso
        - Enviar información a usuarios externos sin acceso al sistema
        - Evitar cambiar la visibilidad global del activo (ej: no pasar a PUBLIC)

    A diferencia de:
        - VisibilityLevel → Define visibilidad estructural del sistema
        - AccessGrant → Define permisos explícitos por usuario/grupo

    PublicShareLink:
        ✔ Permite acceso mediante URL con token único
        ✔ Puede ser temporal, limitado o revocable
        ✔ No expone el activo en buscadores ni navegación del catálogo
        ✔ Es independiente de permisos tradicionales

    EN:
    Allows sharing a catalog asset through a unique public link
    without modifying its VisibilityLevel.

    This is an **exceptional and controlled mechanism**, used for:
        - Temporary sharing of a DataSource or resource
        - External access without requiring authentication
        - Avoiding changes to global visibility (e.g., not switching to PUBLIC)

    It is independent from standard permission and visibility logic.
    """

    # =========================
    # IDENTIFICACIÓN DEL TARGET
    # =========================

    target_type = models.CharField(
        max_length=50,
        help_text=(
            "Tipo de objeto compartido (ej: DataSource, Resource, Artifact). "
            "Permite reutilizar este modelo para múltiples entidades del sistema."
        )
    )

    target_id = models.PositiveBigIntegerField(
        help_text=(
            "ID del objeto compartido. "
            "Debe resolverse dinámicamente según el tipo."
        )
    )

    # =========================
    # ACCESO POR TOKEN
    # =========================

    token = models.CharField(
        max_length=128,
        unique=True,
        editable=False,
        help_text=(
            "Token único del enlace público. "
            "Se utiliza como identificador seguro en la URL."
        )
    )

    is_active = models.BooleanField(
        default=True,
        help_text=(
            "Indica si el enlace está activo. "
            "Puede desactivarse manualmente sin eliminar el registro."
        )
    )

    # =========================
    # CONTROL DE USO
    # =========================

    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=(
            "Fecha de expiración del enlace. "
            "Si se define, el acceso será inválido después de esta fecha."
        )
    )

    max_uses = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text=(
            "Cantidad máxima de usos permitidos. "
            "Si es null, no tiene límite."
        )
    )

    used_count = models.PositiveIntegerField(
        default=0,
        help_text=(
            "Cantidad de veces que el enlace ha sido utilizado."
        )
    )

    # =========================
    # CONFIGURACIÓN DE ACCESO
    # =========================

    allow_download = models.BooleanField(
        default=False,
        help_text=(
            "Define si el usuario que accede mediante el enlace "
            "puede descargar contenido asociado."
        )
    )

    show_metadata_only = models.BooleanField(
        default=True,
        help_text=(
            "Si es True, solo se muestra metadata del objeto. "
            "Si es False, permite acceso completo según configuración."
        )
    )

    requires_password = models.BooleanField(
        default=False,
        help_text=(
            "Indica si el enlace requiere contraseña adicional para acceder."
        )
    )

    password_hash = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text=(
            "Hash de la contraseña requerida para acceder al enlace. "
            "Nunca almacenar la contraseña en texto plano."
        )
    )

    # =========================
    # AUDITORÍA
    # =========================

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="public_links_created",
        help_text="Usuario que generó el enlace."
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del enlace."
    )

    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=(
            "Fecha en que el enlace fue revocado manualmente. "
            "Tiene prioridad sobre is_active."
        )
    )

    # =========================
    # MÉTODOS
    # =========================

    def save(self, *args, **kwargs):
        if not self.token:
            self.token = secrets.token_urlsafe(48)
        super().save(*args, **kwargs)

    def is_valid(self):
        """
        ES:
        Determina si el enlace es válido en el momento actual.

        EN:
        Checks whether the link is currently valid.
        """
        from django.utils import timezone

        if not self.is_active:
            return False

        if self.revoked_at:
            return False

        if self.expires_at and timezone.now() > self.expires_at:
            return False

        if self.max_uses and self.used_count >= self.max_uses:
            return False

        return True

    def register_use(self):
        """
        ES:
        Incrementa el contador de uso del enlace.

        EN:
        Increments the usage counter.
        """
        self.used_count += 1
        self.save(update_fields=["used_count"])

    def __str__(self):
        return f"Public link for {self.target_type} ({self.target_id})"

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo:
        - NO reemplaza VisibilityLevel
        - NO reemplaza AccessGrant
        - Es un mecanismo adicional y controlado

    ✔ Diferencias clave:

        VisibilityLevel:
            → Define visibilidad estructural (catálogo, búsquedas)

        AccessGrant:
            → Define permisos explícitos por usuario/grupo

        PublicShareLink:
            → Permite acceso por enlace directo (no indexado)

    ✔ Casos de uso:

        - Compartir reporte temporal con externos
        - Enviar acceso puntual sin crear usuario
        - Evitar exponer datos en el catálogo público

    ✔ Seguridad:

        - Usar tokens largos y aleatorios (secrets)
        - Permitir expiración y revocación
        - Opcional: protección con contraseña
        - Registrar uso para auditoría

    ✔ Buenas prácticas:

        - No usar como reemplazo permanente de permisos
        - Limitar creación a roles específicos (owner/steward/admin)
        - Auditar accesos en logs

    ✔ Posibles mejoras futuras:

        - Registro de IP de acceso
        - Historial de accesos
        - Restricción por país/IP
        - Integración con auditoría central

    =========================
    """
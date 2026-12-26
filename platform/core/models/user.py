from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    ES:
    Representa un usuario del sistema.

    Este modelo extiende AbstractUser para adaptarse a las necesidades del catálogo,
    incorporando:
        - Identidad más detallada (nombres y apellidos separados)
        - Soporte para usuarios internos y externos
        - Usuarios sin acceso (solo referencia/auditoría)
        - Metadata extensible

    Permite cubrir distintos tipos de usuarios:
        - Usuarios internos (empleados)
        - Usuarios externos (proveedores, consultores)
        - Usuarios simbólicos (sin login, usados para trazabilidad)

    A diferencia de un usuario estándar:
        - Puede existir sin acceso al sistema
        - Puede ser usado solo como referencia (ej: owner histórico)
        - Puede extenderse con metadata flexible

    EN:
    Represents a system user.

    Extends AbstractUser to support governance, auditability,
    and flexible identity management.
    """

    # =========================
    # IDENTIDAD
    # =========================

    first_name = models.CharField(
        max_length=30,
        blank=True,
        null=True,
        help_text="Primer nombre del usuario."
    )

    second_name = models.CharField(
        max_length=30,
        blank=True,
        null=True,
        help_text="Segundo nombre del usuario (opcional)."
    )

    father_lastname = models.CharField(
        max_length=30,
        blank=True,
        null=True,
        help_text="Apellido paterno del usuario."
    )

    mother_lastname = models.CharField(
        max_length=30,
        blank=True,
        null=True,
        help_text="Apellido materno del usuario."
    )

    # Eliminamos last_name por defecto de Django
    last_name = None

    # =========================
    # TIPO DE USUARIO
    # =========================

    is_external = models.BooleanField(
        default=False,
        help_text=(
            "Indica si el usuario es externo a la organización. "
            "Ejemplo: proveedores, consultores, partners."
        )
    )

    login_habilitado = models.BooleanField(
        default=True,
        help_text=(
            "Indica si el usuario puede iniciar sesión. "
            "Si es False, el usuario existe solo para referencia o auditoría "
            "(ej: asignación de ownership histórico)."
        )
    )

    # =========================
    # CONTEXTO ORGANIZACIONAL
    # =========================

    organization = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text=(
            "Nombre de la organización a la que pertenece el usuario. "
            "Se usa como referencia simple (no relacional). "
            "Ejemplo: 'Ministerio X', 'Empresa Y'."
        )
    )

    observations = models.TextField(
        blank=True,
        null=True,
        help_text=(
            "Observaciones adicionales sobre el usuario. "
            "Ejemplo: notas administrativas, contexto de acceso, etc."
        )
    )

    # =========================
    # EXTENSIBILIDAD
    # =========================

    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Metadatos adicionales del usuario para extensiones o plugins. "
            "Ejemplo:\n"
            "- empresa externa\n"
            "- cargo\n"
            "- identificadores externos\n\n"
            "No debe usarse para lógica crítica del sistema."
        )
    )

    def __str__(self):
        return self.username

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo permite 3 tipos de usuarios:

        1. Usuario interno
            - is_external = False
            - login_habilitado = True

        2. Usuario externo
            - is_external = True
            - login_habilitado = True

        3. Usuario simbólico (sin login)
            - login_habilitado = False
            - usado para auditoría, ownership o trazabilidad

    ✔ Casos de uso:

        - Owner de DataSource
        - Steward
        - Usuario que solicita acceso
        - Usuario que aprueba
        - Usuario histórico (aunque ya no tenga acceso)

    ✔ Importante:

        - login_habilitado NO elimina al usuario
        - permite mantener trazabilidad histórica
        - evita pérdida de relaciones (ej: created_by)

    ✔ Diferencia con Django estándar:

        Django:
            usuario = identidad + autenticación

        Aquí:
            usuario = identidad + trazabilidad + (opcional) autenticación

    ✔ Relación con otros modelos:

        - DataSource.created_by → quién lo creó
        - DataSourceClassification.created_by → quién clasificó
        - futuros roles → owner, steward, etc.

    ✔ Mejora futura recomendada:

        - Reemplazar organization (CharField) por FK a Organization
        - Agregar relación con grupos o roles
        - Agregar control de origen (LDAP, OAuth, etc.)

    ✔ Nota sobre nombres:

        Se separan nombres y apellidos para:
            - compatibilidad cultural (ej: Chile, LATAM)
            - mejor representación de identidad

    ✔ Ejemplo:

        username: jretamales
        first_name: Juan
        second_name: Pablo
        father_lastname: Retamales
        mother_lastname: Lepe

    =========================
    """
from django.conf import settings
from django.db import models


class AccessGrant(models.Model):
    """
    ES:
    Define una asignación explícita de acceso sobre un objeto del catálogo.
    = permiso dentro del catálogo/proyecto
    = controla quién puede ver, editar, moderar o administrar registros del catálogo

    Este modelo representa la capa de permisos directos que complementa a
    VisibilityLevel. Mientras VisibilityLevel define la visibilidad base,
    AccessGrant indica qué usuarios, grupos u organizaciones tienen acceso
    concreto a un recurso específico.

    Se utiliza especialmente cuando un objeto tiene visibility_level = RES,
    es decir, "Restricted to selected groups or users".

    A diferencia de:
        - VisibilityLevel → Define la política base de visibilidad
        - PublicShareLink → Permite acceso excepcional mediante enlace público
        - Tag / Classification → Solo agregan metadata descriptiva

    AccessGrant:
        ✔ Permite compartir objetos con usuarios específicos
        ✔ Permite compartir objetos con grupos
        ✔ Permite compartir objetos con organizaciones
        ✔ Puede definir nivel de acceso: lectura, escritura, administración, etc.
        ✔ Es auditable y revocable

    EN:
    Defines an explicit access assignment over a catalog object.

    This model complements VisibilityLevel by specifying which users,
    groups or organizations have concrete access to a specific resource.
    """

    # =========================
    # TIPOS DE OBJETO OBJETIVO
    # =========================

    class TargetType(models.TextChoices):
        """
        ES:
        Tipos de objetos del sistema que pueden recibir permisos explícitos.

        EN:
        System object types that can receive explicit access grants.
        """

        DATASOURCE = "DATASOURCE", "DataSource"
        ORGANIZATION = "ORGANIZATION", "Organization"
        DATA_DOMAIN = "DATA_DOMAIN", "DataDomain"
        GLOSSARY_TERM = "GLOSSARY_TERM", "GlossaryTerm"
        RESOURCE = "RESOURCE", "Resource"
        ARTIFACT = "ARTIFACT", "Artifact"

    # =========================
    # TIPOS DE SUJETO
    # =========================

    class SubjectType(models.TextChoices):
        """
        ES:
        Define a quién se le otorga el acceso.

        USER:
            Usuario individual del sistema.

        GROUP:
            Grupo de usuarios, equipo, área funcional o grupo de permisos.

        ORGANIZATION:
            Organización completa dentro del catálogo.

        EN:
        Defines who receives the access grant.
        """

        USER = "USER", "User"
        GROUP = "GROUP", "Group"
        ORGANIZATION = "ORGANIZATION", "Organization"

    # =========================
    # OBJETO AL QUE SE ACCEDE
    # =========================

    target_type = models.CharField(
        max_length=50,
        choices=TargetType.choices,
        help_text=(
            "Tipo de objeto al que se otorga acceso. "
            "Ejemplo: DATASOURCE, ORGANIZATION, DATA_DOMAIN, GLOSSARY_TERM."
        )
    )

    target_id = models.PositiveBigIntegerField(
        help_text=(
            "ID del objeto al que se otorga acceso. "
            "Debe interpretarse junto con target_type."
        )
    )

    # =========================
    # SUJETO QUE RECIBE ACCESO
    # =========================

    subject_type = models.CharField(
        max_length=50,
        choices=SubjectType.choices,
        help_text=(
            "Tipo de sujeto que recibe acceso. "
            "Puede ser USER, GROUP u ORGANIZATION."
        )
    )

    subject_id = models.PositiveBigIntegerField(
        help_text=(
            "ID del usuario, grupo u organización que recibe acceso. "
            "Debe interpretarse junto con subject_type."
        )
    )

    # =========================
    # NIVEL DE ACCESO
    # =========================

    access_level = models.ForeignKey(
        "core.AccessLevel",
        on_delete=models.PROTECT,
        related_name="access_grants",
        help_text=(
            "Nivel de acceso otorgado al sujeto. "
            "Ejemplo: READ, WRITE, ADMIN, OWNER, STEWARD, según configuración del sistema."
        )
    )

    # =========================
    # ESTADO DEL GRANT
    # =========================

    is_active = models.BooleanField(
        default=True,
        help_text=(
            "Indica si esta asignación de acceso está activa. "
            "Permite revocar permisos sin eliminar historial."
        )
    )

    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=(
            "Fecha opcional de expiración del acceso. "
            "Si se define, el permiso deja de ser válido después de esta fecha."
        )
    )

    # =========================
    # AUDITORÍA
    # =========================

    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="access_grants_created",
        help_text=(
            "Usuario que otorgó este acceso. "
            "Puede ser null si fue creado por migración, fixture o proceso automático."
        )
    )

    granted_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha en que se otorgó el acceso."
    )

    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=(
            "Fecha en que este acceso fue revocado. "
            "Si tiene valor, debe considerarse inválido aunque is_active sea True."
        )
    )

    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="access_grants_revoked",
        help_text="Usuario que revocó este acceso."
    )

    reason = models.TextField(
        blank=True,
        null=True,
        help_text=(
            "Motivo o justificación del acceso otorgado. "
            "Útil para trazabilidad, auditoría o aprobaciones."
        )
    )

    # =========================
    # MÉTODOS
    # =========================

    def is_valid(self):
        """
        ES:
        Determina si el permiso explícito está vigente.

        EN:
        Checks whether this explicit grant is currently valid.
        """
        from django.utils import timezone

        if not self.is_active:
            return False

        if self.revoked_at:
            return False

        if self.expires_at and timezone.now() > self.expires_at:
            return False

        return True

    def revoke(self, user=None):
        """
        ES:
        Revoca el acceso sin eliminar el registro.

        EN:
        Revokes the grant without deleting the record.
        """
        from django.utils import timezone

        self.is_active = False
        self.revoked_at = timezone.now()
        self.revoked_by = user
        self.save(update_fields=["is_active", "revoked_at", "revoked_by"])

    def __str__(self):
        return (
            f"{self.subject_type}:{self.subject_id} -> "
            f"{self.target_type}:{self.target_id} ({self.access_level})"
        )

    class Meta:
        indexes = [
            models.Index(fields=["target_type", "target_id"]),
            models.Index(fields=["subject_type", "subject_id"]),
            models.Index(fields=["is_active"]),
            models.Index(fields=["expires_at"]),
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "target_type",
                    "target_id",
                    "subject_type",
                    "subject_id",
                    "access_level",
                ],
                name="unique_access_grant_per_subject_target_level",
            )
        ]

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo:
        - NO reemplaza VisibilityLevel
        - NO reemplaza PublicShareLink
        - Representa permisos explícitos dentro del sistema

    ✔ Relación con VisibilityLevel:

        VisibilityLevel = PUB
            → Puede ser visible sin AccessGrant.

        VisibilityLevel = INT
            → Puede ser visible para usuarios autenticados.

        VisibilityLevel = IOR
            → Puede ser visible para usuarios de la organización.

        VisibilityLevel = RSI
            → Puede requerir owners, stewards o grants explícitos.

        VisibilityLevel = RES
            → Debe requerir AccessGrant explícito.

    ✔ Uso recomendado con usuarios:

        subject_type = USER
        subject_id = user.id

        Útil cuando:
            - El acceso es excepcional
            - El usuario no pertenece a un grupo adecuado
            - Se requiere trazabilidad individual

    ✔ Uso recomendado con grupos:

        subject_type = GROUP
        subject_id = group.id

        Útil cuando:
            - Varios usuarios comparten el mismo acceso
            - El permiso depende de un equipo, unidad o rol
            - Se quiere evitar administrar permisos usuario por usuario

    ✔ Recomendación práctica:

        Preferir grupos para permisos permanentes.
        Usar usuarios individuales para excepciones.

    ✔ Ejemplo:

        DataSource: "Clientes CRM"
        VisibilityLevel = RES

        AccessGrant:
            target_type = DATASOURCE
            target_id = 15
            subject_type = GROUP
            subject_id = 3
            access_level = READ

        Resultado:
            Solo los usuarios del grupo 3 pueden ver/leer ese DataSource.

    ✔ Buenas prácticas:

        - No eliminar AccessGrant, revocarlo.
        - Guardar granted_by y revoked_by.
        - Usar expires_at para accesos temporales.
        - Registrar reason cuando el acceso venga desde una solicitud formal.
        - Resolver permisos mediante servicios, no directamente en las vistas.

    ✔ Posibles mejoras futuras:

        - Relacionar con AccessRequest
        - Relacionar con evidencia documental
        - Agregar scope de permiso
        - Agregar herencia desde Organization o DataDomain
        - Agregar auditoría de consultas/accesos

    =========================
    """
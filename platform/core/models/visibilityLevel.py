from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class VisibilityLevel(models.Model):
    """
    ES:
    Define el nivel de visibilidad/acceso base de un activo (DataSource).

    Este modelo es una pieza **crítica del comportamiento del sistema**, ya que
    determina quién puede ver un DataSource, incluso antes de considerar permisos
    específicos o roles.

    A diferencia de:
        - Tag → etiquetas libres (no afectan acceso)
        - Classification → metadatos de negocio (no afectan acceso directo)

    VisibilityLevel:
        ✔ Controla la visibilidad efectiva del activo
        ✔ Se utiliza en lógica de autorización
        ✔ Es un conjunto cerrado (no extensible dinámicamente)

    Es equivalente a una "política base de acceso" o "nivel de seguridad".

    EN:
    Defines the base visibility/access level of an asset (DataSource).

    This model directly affects system behavior and access control logic.
    """

    class codes(models.TextChoices):
        """
        ES:
        Niveles de visibilidad disponibles en el sistema.

        IMPORTANTE:
        Estos valores son cerrados porque afectan lógica de acceso.
        No deben ser modificados dinámicamente sin impacto en backend/frontend.

        EN:
        System-defined visibility levels. These are fixed and tied to access logic.
        """

        PUB = "PUB", "Public"
        # Sin autenticación.
        # Visible para cualquier usuario (incluye anónimos).
        # Ej: datasets abiertos o públicos.

        INT = "INT", "Internal"
        # Requiere autenticación.
        # Visible para cualquier usuario autenticado.
        # Puede usarse para datos internos sin restricciones fuertes.

        IOR = "IOR", "Internal to organization"
        # Visible solo para usuarios dentro de la organización asociada.
        # No visible para usuarios externos, aunque estén autenticados.

        RSI = "RSI", "Restricted to involved users"
        # Visible solo para usuarios involucrados por rol el activo:
        # - owners
        # - stewards
        # - usuarios con permisos explícitos
        # No visible para otros usuarios de la organización.

        RES = "RES", "Restricted to selected groups or users"
        # Visible solo para usuarios sin ser parte del equipo del activo:
        # - usuarios específicos
        # - grupos definidos (equipos, áreas, proyectos)
        # La visibilidad depende de asignaciones explícitas.
        # Usado para datos sensibles o críticos.

    code = models.CharField(
        max_length=50,
        choices=codes.choices,
        unique=True,
        help_text=(
            "Código único del nivel de visibilidad. "
            "Se utiliza en lógica interna para determinar acceso al DataSource."
        )
    )

    name = models.CharField(
        max_length=100,
        help_text=(
            "Nombre legible del nivel de visibilidad para mostrar en la interfaz. "
            "Ejemplo: Público, Interno, Restringido."
        )
    )

    description = models.TextField(
        blank=True,
        null=True,
        help_text=(
            "Descripción detallada del nivel de visibilidad, incluyendo "
            "criterios de acceso, restricciones y casos de uso."
        )
    )

    def __str__(self):
        return self.name

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo:
        - Controla acceso y visibilidad REAL del DataSource
        - Es parte del motor de seguridad del sistema
        - No es un metadato decorativo

    ✔ Se usa para:
        - Filtrar qué DataSources puede ver un usuario
        - Determinar visibilidad en listados, APIs y UI
        - Definir comportamiento base antes de aplicar permisos finos

    ✔ Orden conceptual de acceso:

        1. VisibilityLevel (este modelo)
        2. Permisos explícitos (roles, grants, etc.)
        3. Reglas adicionales (ej: por clasificación)

    ✔ Ejemplo:

        DataSource: "Clientes CRM"

        VisibilityLevel = RES
            → Solo usuarios/grupos explícitos pueden verlo

        Classification:
            - Sensibilidad: PII

        Tag:
            - oracle
            - etl

    ✔ Importante:

        - VisibilityLevel NO reemplaza permisos finos
        - VisibilityLevel NO es una clasificación de negocio
        - VisibilityLevel NO debe ser dinámico

    ✔ Regla recomendada:

        Si Classification indica "datos sensibles (PII)",
        entonces VisibilityLevel no debería ser PUB.

    ✔ Posible mejora futura:

        Podrías renombrar conceptualmente a:
            - AccessLevel
            - SecurityLevel

        Pero "VisibilityLevel" es correcto si lo enfocas en visibilidad.

    =========================
    """
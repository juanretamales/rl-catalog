from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class ArtifactRole(models.Model):
    """
    ES:
    Representa un rol funcional o de responsabilidad asociado a un Artifact.

    Este modelo permite definir tipos de participación sobre un artefacto,
    por ejemplo:

        - Owner
        - Maintainer
        - Developer
        - Operator
        - Reviewer

    Su objetivo es soportar gobierno y trazabilidad sobre procesos o jobs,
    separando claramente los roles del artefacto de los roles sobre los datos.

    A diferencia de los permisos técnicos del sistema, este modelo representa
    roles de negocio, operación o responsabilidad sobre el Artifact.

    EN:
    Represents a functional or responsibility role associated with an Artifact.
    """

    name = models.CharField(
        max_length=255,
        help_text=(
            "Nombre del rol asociado al Artifact. "
            "Ejemplo: Owner, Maintainer, Developer, Operator."
        )
    )

    description = models.TextField(
        blank=True,
        null=True,
        help_text=(
            "Descripción del rol, su propósito y alcance dentro del gobierno "
            "o mantenimiento del Artifact."
        )
    )

    def __str__(self):
        return self.name

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - roles sobre procesos/artefactos
        - responsabilidades funcionales

    ✔ Se usa para:
        - ownership de jobs
        - trazabilidad operativa
        - gobierno de procesos

    ✔ No debe confundirse con:
        - roles de acceso del sistema
        - roles sobre DataSources
        - permisos técnicos

    ✔ Posible evolución:
        Crear un modelo intermedio tipo ArtifactUserRole para asignar usuarios
        concretos a un Artifact con uno o más roles.

    =========================
    """
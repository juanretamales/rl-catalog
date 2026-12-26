from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class Licence(models.Model):
    """
    ES:
    Representa la licencia asociada a un DataSource.

    La licencia define las condiciones de uso del activo de datos,
    incluyendo restricciones y permisos sobre:
        - uso
        - redistribución
        - modificación
        - atribución

    Es especialmente relevante en catálogos públicos o híbridos,
    pero también puede utilizarse en entornos privados para definir
    políticas internas de uso de datos.

    A diferencia de:
        - VisibilityLevel → define quién puede ver el dato
        - Classification → define características del dato

    Licence define:
        👉 qué se puede hacer con el dato

    EN:
    Represents the license associated with a DataSource.

    It defines the terms under which the data can be used,
    shared, or modified.
    """

    code = models.CharField(
        max_length=50,
        unique=True,
        help_text=(
            "Código único de la licencia. Debe ser estable y utilizado para lógica interna. "
            "Ejemplo: CC-BY-4.0, CC0, INTERNAL, CONFIDENTIAL."
        )
    )

    name = models.CharField(
        max_length=255,
        help_text=(
            "Nombre legible de la licencia para mostrar en la interfaz. "
            "Ejemplo: Creative Commons Attribution 4.0."
        )
    )

    description = models.TextField(
        blank=True,
        null=True,
        help_text=(
            "Descripción de la licencia, incluyendo restricciones, permisos y condiciones de uso."
        )
    )

    url = models.URLField(
        blank=True,
        null=True,
        help_text=(
            "Enlace a la documentación oficial de la licencia. "
            "Útil para referencia legal o detalles completos."
        )
    )

    def __str__(self):
        return self.name

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - Condiciones de uso del DataSource
        - Marco legal o normativo

    ✔ Se usa para:
        - Catálogos públicos (open data)
        - Catálogos internos (políticas de uso)
        - Entornos híbridos

    ✔ Diferencia clave:

        VisibilityLevel = quién puede ver
        Licence = qué puede hacer con el dato

    ✔ Ejemplos de licencias:

        Públicas:
            - CC0
            - CC-BY-4.0
            - Open Data Commons

        Internas:
            - Uso interno
            - Confidencial
            - Solo BI
            - No redistribuible

    ✔ Ejemplo completo:

        DataSource: "Datos de transporte público"

        VisibilityLevel:
            PUB

        Licence:
            CC-BY-4.0

        → Cualquiera puede verlo y reutilizarlo con atribución

    ✔ Nota:

        Este modelo no controla acceso.
        Solo define condiciones de uso una vez que el acceso ya fue permitido.

    ✔ Mejora futura opcional:

        - agregar tipo de licencia (pública / interna)
        - agregar flags estructurados (ej: allow_commercial_use, allow_modification)
        - integrar con validaciones automáticas (ej: si es público → debe tener licencia abierta)

    =========================
    """
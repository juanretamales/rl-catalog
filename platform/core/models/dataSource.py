from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
import uuid
# from core.utils.security_utils import generate_code_str_uuid4 as generate_code
# from portal.utils.content_utils import render_markdown_safe, render_markdown_bootstrap

# from datasource.models.dataDomain import DataDomain
# from datasource.models.organization import Organization
# from datasource.models.tag import Tag
# from datasource.models.dataSourceType import DataSourceType

def generate_code_str_uuid4():
    return str(uuid.uuid4()).upper()


class DataSource(models.Model):
    """
    ES:
    Representa un activo de datos catalogable dentro del sistema.

    Un DataSource puede corresponder a una fuente de entrada, salida, consulta
    o producto de datos, por ejemplo: base de datos, API, archivo, dashboard,
    reporte o dataset publicado.

    Es el objeto central del catálogo y concentra metadata técnica, descriptiva,
    de gobernanza, seguridad y trazabilidad.

    Además de representar activos de datos tradicionales como bases de datos,
    APIs, archivos o dashboards, un DataSource también puede utilizarse para
    catalogar sistemas, aplicaciones o plataformas cuando estos constituyen un
    activo relevante para la organización.

    Ejemplos:

    - Sistema ERP
    - Sistema CRM
    - Portal Institucional
    - Plataforma de Analítica
    - Sistema de Gestión Electoral

    En estos casos, el DataSource representa el activo catalogado y documentado,
    mientras que los procesos, integraciones, jobs o pipelines asociados deben
    modelarse mediante Artifact.

    Regla conceptual:
        - DataSource = qué existe
        - Artifact   = qué ocurre sobre ese activo

    EN:
    Represents a catalogable data asset in the system.
    """

    class Status(models.TextChoices):
        PUBLISHED = "PUBLISHED", "Publicado"
        DRAFT = "DRAFT", "Borrador"
        DISABLED = "DISABLED", "Deshabilitado"
        DELETED = "DELETED", "Eliminado"
        DEPRECATED = "DEPRECATED", "Obsoleto"

    code = models.CharField(
        max_length=100,
        unique=True,
        null=False,
        default=generate_code_str_uuid4,
        help_text=(
            "Código único del datasource. Debe ser corto, estable y no cambiar en el tiempo. "
            "Se utiliza para integraciones, referencias internas y automatizaciones. "
            "Ejemplo: SYS-CAT-001, portal, DB1, API-ventas."
        )
    )

    name = models.CharField(
        max_length=255,
        help_text="Nombre principal del DataSource."
    )

    description = models.TextField(
        blank=True,
        null=True,
        help_text="Descripción breve o resumida del DataSource."
    )

    content = models.TextField(
        blank=True,
        null=True,
        help_text=(
            "Descripción extendida del DataSource. Puede incluir contexto funcional, "
            "origen, estructura, cobertura, calidad, limitaciones o frecuencia de actualización."
        )
    )

    data_source_type = models.ForeignKey(
        "core.DataSourceType",
        on_delete=models.CASCADE,
        related_name="datasources",
        help_text=(
            "Tipo macro del DataSource. Define su naturaleza técnica "
            "(ej: API, base de datos, archivo, dashboard) y la estructura esperada "
            "de su metadata."
        )
    )

    metadata = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Metadatos generales del DataSource (no estructurales). "
            "Principalmente usado por plugins o integraciones para guardar información específica"
            "Ejemplo: connection info, owner técnico, config general. "
            "Para estructura interna usar DataSourceStructure y DataSourceField."
        )
    )

    tags = models.ManyToManyField(
        "core.Tag",
        blank=True,
        related_name="datasources",
        help_text=(
            "Etiquetas libres asociadas al DataSource. Sirven para búsqueda, filtrado "
            "y organización flexible."
        )
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PUBLISHED,
        help_text="Estado actual del DataSource dentro del catálogo."
    )

    licence = models.ForeignKey(
        "core.Licence",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="datasources",
        help_text=(
            "Licencia o condición de uso asociada al DataSource. Define qué puede hacerse "
            "con el activo una vez permitido el acceso."
        )
    )

    visibility_level = models.ForeignKey(
        "core.VisibilityLevel",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="datasources",
        help_text=(
            "Nivel base de visibilidad/acceso del DataSource. Determina quién puede verlo "
            "según las políticas del sistema."
        )
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_datasources",
        help_text="Usuario que creó el DataSource."
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del DataSource."
    )

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["status"]),
            models.Index(fields=["data_source_type"]),
            models.Index(fields=["visibility_level"]),
            models.Index(fields=["status", "id"]),
            models.Index(fields=["visibility_level", "status"]),
        ]

    def clean(self):
        super().clean()

        # Validación de metadata mediante DataSourceHandler
        if hasattr(self, "data_source_type") and self.data_source_type_id:
            from core.datasource_handlers import (
                DataSourceHandlerRegistry,
                MetadataValidationError,
            )

            handler = DataSourceHandlerRegistry.get_handler(
                self.data_source_type.code
            )

            if self.metadata is None:
                self.metadata = handler.get_default_metadata()
            else:
                self.metadata = handler.normalize_metadata(self.metadata)

            try:
                self.metadata = handler.validate_metadata(self.metadata)
            except MetadataValidationError as e:
                raise ValidationError({"metadata": str(e)})


    def __str__(self):
        return self.name

    @property
    def description_html(self):
        from core.utils.content_utils import render_markdown_bootstrap
        return render_markdown_bootstrap(self.description)

    @property
    def content_html(self):
        from core.utils.content_utils import render_markdown_bootstrap
        return render_markdown_bootstrap(self.content)

    @property
    def primary_domain(self):
        """
        ES:
        Devuelve el dominio principal del DataSource.

        Regla:
        - Si existe un dominio marcado como principal, se utiliza ese.
        - Si no existe, se usa un dominio fallback solo en lectura,
          tomando el primero según orden del dominio.

        Nota:
        El fallback no modifica la base de datos; solo resuelve la lectura
        de manera consistente mientras el modelo siga siendo flexible.

        EN:
        Returns the primary domain of the DataSource.
        """
        primary_link = self.domain_links.filter(is_primary=True).select_related("domain").first()
        if primary_link:
            return primary_link.domain

        fallback_link = (
            self.domain_links
            .select_related("domain")
            .order_by("domain__sort_order", "domain__name", "id")
            .first()
        )
        return fallback_link.domain if fallback_link else None

    @property
    def active_tags(self):
        from core.models.tag import Tag
        return self.tags.filter(status=Tag.Status.ACTIVE)

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ DataSource es el activo principal del catálogo.

    ✔ El dominio principal se resuelve así:
        - explícito si existe is_primary=True
        - fallback ordenado si no existe uno principal

    ✔ El fallback es solo de lectura.
      No promueve ni persiste cambios automáticamente.

    ✔ Esto permite:
        - flexibilidad en el modelo
        - consistencia en consultas
        - endurecer reglas más adelante sin romper consumo

    =========================
    """
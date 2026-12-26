from django.core.exceptions import ValidationError
from django.db import models


class DataSourceType(models.Model):
    """
    ES:
    Representa el tipo técnico o funcional de un DataSource.

    Un DataSourceType NO representa una fuente concreta, sino una categoría,
    plantilla o tipo reutilizable para clasificar activos de datos.

    Además, este modelo permite construir jerarquías de tipos, por ejemplo:

        Database
            └── Schema
                    └── Table
                            └── Column

        DataSourceType
        ├── Motor PostgreSQL
        │   └── Base de datos PostgreSQL
        │       └── Esquema PostgreSQL
        │           └── Tabla
        │
        └── Motor Oracle
            └── Servicio Oracle
                └── Esquema / Usuario Oracle
                    └── Tabla

        API
            └── Endpoint

        File
            ├── CSV
            ├── Excel
            └── JSON

    Esto permite que el catálogo entienda mejor la estructura esperada de los
    activos y pueda adaptar formularios, metadata, validaciones y visualizaciones.

    Ejemplo:

        DataSourceType:
            Database > Schema > Table

        DataSource real:
            PostgreSQL Producción > public > users

    EN:
    Represents the technical or functional type of a DataSource.

    A DataSourceType does NOT represent a concrete data asset. It represents
    a reusable category or template used to classify DataSources.

    This model also supports hierarchical types, such as:

        Database > Schema > Table > Column
        API > Endpoint
        File > CSV

    Its main purpose is to:
        - classify DataSources technically
        - define expected metadata schemas
        - support validation and type-specific behavior
        - improve UI rendering and editing
        - support hierarchical catalog navigation
    """

    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        blank=True,
        null=True,
        related_name="children",
        help_text=(
            "Tipo padre del DataSourceType. "
            "Permite construir jerarquías como Database > Schema > Table > Column. "
            "Debe dejarse vacío cuando el tipo es de nivel raíz, por ejemplo Database, API o File."
        ),
    )

    code = models.SlugField(
        max_length=100,
        unique=True,
        help_text=(
            "Código único, estable y legible del tipo de DataSource. "
            "Se recomienda usar minúsculas y guiones. "
            "Ejemplos: database, schema, table, column, api, endpoint, dashboard."
        ),
    )

    name = models.CharField(
        max_length=255,
        help_text=(
            "Nombre visible del tipo de DataSource. "
            "Ejemplos: Base de datos, Esquema, Tabla, Columna, API, Endpoint."
        ),
    )

    description = models.TextField(
        blank=True,
        null=True,
        help_text=(
            "Descripción del tipo de DataSource, su significado y cuándo debe utilizarse."
        ),
    )

    json_schema = models.JSONField(
        blank=True,
        null=True,
        help_text=(
            "Esquema JSON utilizado para validar el campo metadata de los DataSources "
            "que pertenezcan a este tipo. "
            "Permite definir estructura, campos requeridos y restricciones específicas."
        ),
    )

    version = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text=(
            "Versión del esquema o definición de este tipo de DataSource. "
            "Útil para evolución controlada de metadata o compatibilidad futura. "
            "Ejemplo: 1.0.0."
        ),
    )

    icon = models.TextField(
        blank=True,
        null=True,
        help_text=(
            "Icono representativo del tipo de DataSource. "
            "Puede ser un nombre de icono Bootstrap, SVG o referencia interpretada por el frontend. "
            "Ejemplos: bi-database, bi-table, bi-filetype-csv, bi-diagram-3."
        ),
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        help_text=(
            "Orden de visualización dentro del mismo nivel jerárquico. "
            "Permite mostrar primero tipos más importantes o frecuentes."
        ),
    )

    is_active = models.BooleanField(
        default=True,
        help_text=(
            "Indica si este tipo está activo y disponible para ser usado en nuevos DataSources. "
            "Si se desactiva, puede mantenerse para compatibilidad histórica."
        ),
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del tipo de DataSource.",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación del tipo de DataSource.",
    )

    class Meta:
        ordering = ["parent__name", "sort_order", "name"]
        verbose_name = "DataSource Type"
        verbose_name_plural = "DataSource Types"

    def __str__(self):
        """
        Retorna una representación legible del tipo.

        Si el tipo pertenece a una jerarquía, se muestra el camino completo:

            Database > Schema > Table

        Esto ayuda en el admin de Django, formularios y vistas.
        """
        return self.full_path

    @property
    def full_path(self):
        """
        Retorna la ruta jerárquica completa del tipo.

        Ejemplo:
            Database > Schema > Table
        """
        ancestors = []
        current = self

        while current:
            ancestors.append(current.name)
            current = current.parent

        return " > ".join(reversed(ancestors))

    @property
    def display_name(self):
        """
        Retorna un nombre amigable que incluye el motor si está implícito en el código
        para evitar duplicados visuales en los dropdowns (ej. 'Tabla' vs 'Tabla (PostgreSQL)').
        """
        if self.code and "_" in self.code:
            parts = self.code.split("_")
            if len(parts) >= 2:
                engine = parts[0].capitalize()
                # Correcciones estéticas rápidas
                if engine == 'Sqlserver': engine = 'SQL Server'
                if engine == 'Mariadb': engine = 'MariaDB'
                if engine == 'Mongodb': engine = 'MongoDB'
                return f"{self.name} ({engine})"
        return self.name

    def clean(self):
        """
        Valida reglas de integridad para la jerarquía.

        Reglas:
            - Un tipo no puede ser padre de sí mismo.
            - La jerarquía no puede tener ciclos.
              Ejemplo inválido:
                  Database > Schema > Table > Database
        """
        super().clean()

        if self.parent_id and self.parent_id == self.id:
            raise ValidationError(
                "Un DataSourceType no puede ser padre de sí mismo."
            )

        parent = self.parent

        while parent:
            if parent.id == self.id:
                raise ValidationError(
                    "La jerarquía de DataSourceType no puede tener ciclos."
                )
            parent = parent.parent

    def save(self, *args, **kwargs):
        """
        Ejecuta validaciones antes de guardar.

        Esto asegura que las reglas de jerarquía también se apliquen cuando
        el objeto se guarde desde scripts, fixtures, admin o formularios.
        """
        self.full_clean()
        super().save(*args, **kwargs)

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo NO representa una fuente concreta.
      Representa una categoría o plantilla reutilizable.

    ✔ Se usa para:
        - tipificar DataSources
        - validar metadata
        - adaptar formularios según tipo
        - adaptar la UI según tipo
        - definir comportamiento técnico común
        - construir navegación jerárquica por tipo

    ✔ Ejemplos de tipos raíz:
        - Database
        - API
        - File
        - Dashboard
        - ETL
        - Repository
        - External Service

    ✔ Ejemplos de tipos hijos:
        - Database > Schema
        - Schema > Table
        - Table > Column
        - API > Endpoint
        - File > CSV
        - File > Excel

    ✔ Relación esperada:
        - Un DataSource pertenece a un solo DataSourceType.
        - Un DataSourceType puede ser usado por muchos DataSources.
        - Un DataSourceType puede tener un tipo padre.
        - Un DataSourceType puede tener muchos tipos hijos.

    ✔ Diferencia importante:
        - DataSourceType = qué tipo de activo es.
        - DataSource = activo concreto.
        - DataSource.parent = jerarquía real de activos.
        - DataSourceType.parent = jerarquía conceptual de tipos.
        - Classification = atributos de negocio/gobierno.
        - Tag = etiquetado libre.

    ✔ Ejemplo:

        DataSourceType:
            Database
                └── Schema
                        └── Table

        DataSource:
            PostgreSQL Producción
                └── public
                        └── users

    ✔ Recomendación:
        No usar DataSourceType para modelar activos reales.

        Correcto:
            DataSourceType = Table
            DataSource = users

        Incorrecto:
            DataSourceType = users

    ✔ Ejemplo de json_schema para API:

        {
            "type": "object",
            "properties": {
                "base_url": {"type": "string"},
                "auth_type": {"type": "string"},
                "format": {"type": "string"}
            },
            "required": ["base_url"]
        }

    ✔ Ejemplo de json_schema para Table:

        {
            "type": "object",
            "properties": {
                "database": {"type": "string"},
                "schema": {"type": "string"},
                "table_name": {"type": "string"},
                "engine": {"type": "string"}
            },
            "required": ["schema", "table_name"]
        }

    =========================
    """
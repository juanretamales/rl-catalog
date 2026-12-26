from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class DataSourceRelation(models.Model):
    """
    ES:
    Representa una relación explícita entre dos DataSources, con posibilidad
    opcional de detallar la relación a nivel de estructura técnica interna.

    Este modelo permite conectar activos de datos entre sí para reflejar:
        - dependencias
        - transformaciones
        - consumo
        - relaciones semánticas
        - lineage lógico

    Además, permite refinar la relación indicando estructuras internas específicas
    del DataSource, por ejemplo:
        - una tabla concreta dentro de una base de datos
        - una vista específica
        - un endpoint particular
        - una hoja dentro de un archivo

    Filosofía del modelo:
        - DataSourceRelation sigue representando la relación principal entre activos
        - from_structure / to_structure agregan precisión técnica opcional
        - no son obligatorios, para no forzar complejidad cuando no sea necesaria

    A diferencia de:
        - ArtifactRelation → representa la relación entre DataSources dentro del contexto de un Artifact
        - este modelo → representa una relación directa entre activos, aunque pueda refinarse técnicamente

    Responde a:
        👉 ¿Cómo se relaciona este DataSource con otro?
        👉 ¿Y, opcionalmente, qué estructuras internas participan en esa relación?

    EN:
    Represents an explicit relationship between two DataSources, optionally refined
    at the level of internal technical structures.
    """

    class RelationType(models.TextChoices):
        """
        ES:
        Tipo de relación entre DataSources.

        DEPENDS_ON:
            Este DataSource depende del otro.

        PRODUCES:
            Este DataSource genera o produce el otro.

        DERIVED_FROM:
            Este DataSource es derivado del otro.

        CONSUMES:
            Este DataSource consume datos del otro.

        RELATED:
            Relación general sin semántica específica.

        EN:
        Type of relationship between DataSources.
        """
        DEPENDS_ON = "DEPENDS_ON", "Depends on"
        PRODUCES = "PRODUCES", "Produces"
        DERIVED_FROM = "DERIVED_FROM", "Derived from"
        CONSUMES = "CONSUMES", "Consumes"
        RELATED = "RELATED", "Related"

    class LineageType(models.TextChoices):
        """Es el tipo de relación que tiene entre DataSouce

        Args:
            models (_type_): _description_
        """
        TRANSFORMS = "TRANSFORMS"   # transformación | El origen es procesado y transformado en el destino.
        COPIES = "COPIES"           # copia exacta | El destino es una copia del origen sin cambios significativos.
        MOVES = "MOVES"             # traslado | El dato se traslada de un lugar a otro.
        AGGREGATES = "AGGREGATES"   # agregación | El destino resume o agrupa datos del origen.
        FILTERS = "FILTERS"         # filtrado | El destino es un subconjunto del origen.
        JOINS = "JOINS"             # unión | El destino combina múltiples fuentes.
        CONSUMES = "CONSUMES"       # solo lectura | El destino usa el origen sin modificarlo.
        PRODUCES = "PRODUCES"       # output final | El origen genera el destino como output final.
        DERIVES = "DERIVES"         # derivado lógico | El destino se basa en el origen conceptualmente, pero no necesariamente de forma directa.
        DEPENDS_ON = "DEPENDS_ON"   # dependencia | El destino depende del origen, pero no necesariamente hay flujo directo de datos.

    class LineageConfidence(models.TextChoices):
        """Define el nivel de confianza u origen de una relación de linaje.
        
        No describe el activo de datos en sí, sino cómo fue obtenida la relación entre un origen y un destino dentro del catálogo.

        Su función principal es permitir distinguir si una relación fue:

        1. declarada manualmente por una persona
        2. inferida por reglas o heurísticas
        3. detectada automáticamente por un conector, parser o proceso técnico

        Esto resulta especialmente importante en un modelo como RL Catalog, donde el linaje puede construirse de forma progresiva y por múltiples mecanismos, sin depender exclusivamente de ingesta automática.

        Args:
            models (_type_): _description_
        """
        MANUAL = "MANUAL", "Manual" # Indica que la relación fue registrada explícitamente por una persona.
        INFERRED = "INFERRED", "Inferido" # Indica que la relación fue deducida por una regla o heurística, pero no confirmada automáticamente de forma determinística.
        AUTOMATED = "AUTOMATED", "Automático" # Indica que la relación fue obtenida automáticamente desde una fuente técnica confiable.

    from_datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="relations_from",
        help_text=(
            "DataSource origen de la relación. "
            "Normalmente representa el activo upstream, consumidor o derivado."
        )
    )

    to_datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="relations_to",
        help_text=(
            "DataSource destino de la relación. "
            "Normalmente representa el activo downstream, fuente consumida o destino derivado."
        )
    )

    from_structure = models.ForeignKey(
        "core.DataSourceStructure",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="relations_from",
        help_text=(
            "Estructura técnica específica de origen dentro del DataSource origen. "
            "Es opcional y se usa para dar mayor precisión al lineage o la dependencia."
        )
    )

    to_structure = models.ForeignKey(
        "core.DataSourceStructure",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="relations_to",
        help_text=(
            "Estructura técnica específica de destino dentro del DataSource destino. "
            "Es opcional y se usa para detallar mejor la relación."
        )
    )
    relation_type = models.CharField(
        max_length=30,
        choices=RelationType.choices,
        default=RelationType.RELATED,
        null=True, blank=True,
        help_text=(
            "Tipo de relación entre DataSources dentro del Artifact. "
            "Permite interpretar mejor el flujo o transformación."
        )
    )

    lineage_type = models.CharField(
        max_length=20,
        choices=LineageType.choices,
        default=LineageType.COPIES,
        null=True, blank=True,
        help_text=(
            "Tipo de relación entre los Artifact. "
            "Permite definir el tipo de relación semántica entre dos DataSource dentro del lineage."
        )
    )
    lineage_confidence = models.CharField(
        max_length=20,
        choices=LineageConfidence.choices,
        default=LineageConfidence.MANUAL,
        null=True, blank=True,
        help_text=(
            "Define el nivel de confianza u origen de una relación de linaje. "
            "No describe el activo de datos en sí, sino cómo fue obtenida la relación entre un origen y un destino dentro del catálogo."
        )
    )

    label = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text=(
            "Etiqueta opcional en lenguaje natural para describir la relación. "
            "Ejemplo: 'Carga diaria desde CRM', 'Transformación mensual', "
            "'Consumo parcial de clientes'."
        )
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_ds_relations",
        help_text="Usuario que creó la relación."
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación de la relación."
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="updated_ds_relations",
        help_text="Último usuario que actualizó la relación."
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación de la relación."
    )

    class Meta:
        unique_together = [
            (
                "from_datasource",
                "to_datasource",
                "from_structure",
                "to_structure",
                "relation_type",
            )
        ]
        indexes = [
            models.Index(fields=["from_datasource"]),
            models.Index(fields=["to_datasource"]),
            models.Index(fields=["from_structure"]),
            models.Index(fields=["to_structure"]),
            models.Index(fields=["relation_type"]),
        ]

    def clean(self):
        """
        ES:
        Validaciones del modelo:

        - Evita que un DataSource se relacione consigo mismo sin mayor contexto.
        - Si se informa from_structure, debe pertenecer al from_datasource.
        - Si se informa to_structure, debe pertenecer al to_datasource.
        - Si ambos DataSources son iguales, se permite solo si la relación
          está refinada por estructuras distintas.
        - Si ambas estructuras están informadas, no pueden ser la misma.

        EN:
        Validation logic for datasource and structure-aware relations.
        """
        super().clean()

        same_datasource = self.from_datasource_id == self.to_datasource_id

        if self.from_structure and self.from_structure.datasource_id != self.from_datasource_id:
            raise ValidationError(
                {"from_structure": "La estructura de origen debe pertenecer al DataSource origen."}
            )

        if self.to_structure and self.to_structure.datasource_id != self.to_datasource_id:
            raise ValidationError(
                {"to_structure": "La estructura de destino debe pertenecer al DataSource destino."}
            )

        if same_datasource:
            if not self.from_structure and not self.to_structure:
                raise ValidationError(
                    "Un DataSource no puede relacionarse consigo mismo sin especificar estructuras."
                )

            if (
                self.from_structure_id
                and self.to_structure_id
                and self.from_structure_id == self.to_structure_id
            ):
                raise ValidationError(
                    "La estructura de origen y destino no pueden ser la misma cuando el DataSource es el mismo."
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        base = f"{self.from_datasource} → {self.to_datasource} ({self.relation_type})"
        if self.from_structure or self.to_structure:
            return f"{base} [{self.from_structure or '-'} → {self.to_structure or '-'}]"
        return base

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - relaciones entre DataSources
        - dependencias de datos
        - base para lineage lógico
        - refinamiento opcional a nivel de estructura

    ✔ Se usa para:
        - navegar entre activos relacionados
        - entender dependencias
        - analizar impacto de cambios
        - documentar flujos de datos
        - detallar relaciones internas sin cambiar el activo principal

    ✔ Diferencia conceptual:

        DataSourceRelation = relación directa entre activos
        ArtifactRelation   = relación entre activos dentro de un proceso

    ✔ Uso de estructuras:

        - from_structure y to_structure son opcionales
        - se usan cuando necesitas más precisión técnica
        - no reemplazan la relación principal entre DataSources

    ✔ Ejemplos:

        Caso simple:
            DataSource A → DataSource B (DERIVED_FROM)

        Caso detallado:
            Base CRM → DWH Clientes (DERIVED_FROM)
            public.clientes → dw.clientes_dim

    ✔ Importante:

        - la dirección importa (from → to)
        - el tipo de relación define la semántica
        - RELATED se usa cuando no hay semántica más específica
        - las estructuras deben pertenecer a sus DataSources respectivos

    ✔ Se permite relación dentro del mismo DataSource solo si:
        - se especifican estructuras distintas
        - esto sirve para modelar relaciones internas entre componentes
          del mismo activo, por ejemplo tabla → vista

    ✔ Buenas prácticas:

        - usar relation_type en vez de depender solo de label
        - mantener consistencia en la dirección (upstream → downstream)
        - usar estructuras solo cuando agreguen valor real

    ✔ Posibles mejoras futuras:
        - agregar source = manual / automático
        - agregar criticidad o peso de la relación
        - extender a nivel campo si más adelante necesitas field lineage
        - integrar con Artifact para lineage híbrido

    =========================
    """
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
# from datasource.models.artifact import Artifact
# from datasource.models.dataSource import DataSource

class ArtifactRelation(models.Model):
    """
    ES:
    Representa una relación entre DataSources contextualizada dentro de un Artifact.

    Este modelo permite describir cómo un Artifact conecta activos de datos,
    indicando qué DataSource entra, cuál sale, y bajo qué contexto o transformación
    ocurre la relación.

    Es especialmente útil para:
        - linaje explicado por proceso
        - trazabilidad de flujos dentro de ETL, jobs o pipelines
        - distinguir relaciones genéricas entre DataSources de relaciones
          producidas por un Artifact específico

    A diferencia de:
        - DataSourceRelation → relación directa entre activos, sin necesidad de proceso
        - ArtifactRelation → relación de flujo dentro de un Artifact concreto

    Responde a:
        👉 ¿Cómo conecta este Artifact un DataSource con otro?

    EN:
    Represents a relationship between DataSources within the context of an Artifact.

    It is useful for process-aware lineage and traceability.
    """

    class RelationType(models.TextChoices):
        """
        ES:
        Tipo de relación entre DataSources dentro del Artifact.

        INPUT_TO_OUTPUT:
            Un DataSource de entrada contribuye a generar un DataSource de salida.

        TRANSFORMS:
            El Artifact transforma un DataSource en otro.

        LOADS_INTO:
            El Artifact carga datos desde un origen hacia un destino.

        ENRICHES:
            El Artifact enriquece un DataSource usando otro.

        RELATED:
            Relación general dentro del Artifact sin semántica más específica.

        EN:
        Type of relationship between DataSources inside the Artifact.
        """
        INPUT_TO_OUTPUT = "INPUT_TO_OUTPUT", "Input to output"
        TRANSFORMS = "TRANSFORMS", "Transforms"
        LOADS_INTO = "LOADS_INTO", "Loads into"
        ENRICHES = "ENRICHES", "Enriches"
        RELATED = "RELATED", "Related"

    class LineageType(models.TextChoices):
        """Definir el tipo de relación semántica entre dos DataSource dentro del lineage.

        Mientras que el lineage básico responde:

            “A está relacionado con B”

        LineageType permite responder:

            “¿Cómo está relacionado A con B?”

        Esto transforma el lineage de un simple grafo de conexiones a un modelo comprensible de flujo de datos.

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
        null=True,
        blank=True,
        related_name="artifact_relations_from",
        help_text=(
            "DataSource origen dentro de la relación del Artifact. "
            "Normalmente representa un input o activo upstream."
        )
    )

    to_datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="artifact_relations_to",
        help_text=(
            "DataSource destino dentro de la relación del Artifact. "
            "Normalmente representa un output o activo downstream."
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
            "Ejemplo: 'Carga incremental diaria', 'Agregación mensual', "
            "'Cruce con tabla maestra'."
        )
    )

    artifact = models.ForeignKey(
        "core.Artifact",
        on_delete=models.CASCADE,
        related_name="relations",
        help_text=(
            "Artifact dentro del cual ocurre esta relación entre DataSources."
        )
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_artifact_relations",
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
        related_name="updated_artifact_relations",
        help_text="Último usuario que actualizó la relación."
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación de la relación."
    )

    class Meta:
        unique_together = [("artifact", "from_datasource", "to_datasource", "relation_type")]
        indexes = [
            models.Index(fields=["artifact"]),
            models.Index(fields=["from_datasource"]),
            models.Index(fields=["to_datasource"]),
            models.Index(fields=["relation_type"]),
        ]

    def clean(self):
        """
        ES:
        Validaciones del modelo:

        - Debe existir al menos un DataSource origen o destino.
        - Si ambos existen, no pueden ser el mismo DataSource.
        - Mantiene consistencia básica del flujo dentro del Artifact.

        EN:
        Validation rules for process-aware datasource relations.
        """
        super().clean()

        if not self.from_datasource and not self.to_datasource:
            raise ValidationError(
                "Debe indicar al menos un DataSource origen o destino."
            )

        if (
            self.from_datasource_id
            and self.to_datasource_id
            and self.from_datasource_id == self.to_datasource_id
        ):
            raise ValidationError(
                "El DataSource origen y destino no pueden ser el mismo."
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.artifact} - {self.from_datasource} → {self.to_datasource}"

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - relaciones entre DataSources dentro de un Artifact
        - linaje contextualizado por proceso
        - trazabilidad de transformaciones o cargas

    ✔ Se usa para:
        - documentar cómo un Artifact conecta inputs y outputs
        - explicar relaciones derivadas de ETL, pipelines o jobs
        - construir lineage con contexto técnico

    ✔ Diferencia conceptual:

        DataSourceRelation = relación directa entre activos
        ArtifactRelation   = relación entre activos dentro de un proceso específico

    ✔ Ejemplo:

        Artifact: "ETL Clientes CRM a DWH"

        Relación:
            from_datasource = "Tabla CRM"
            to_datasource   = "Tabla Clientes DWH"
            relation_type   = INPUT_TO_OUTPUT

    ✔ Se permite null en from_datasource o to_datasource para flexibilidad,
      por ejemplo en casos donde:
        - solo quieres documentar una salida generada
        - solo quieres marcar un input relevante
        - el flujo aún está incompleto

      Pero al menos uno de los dos debe existir.

    ✔ Buenas prácticas:
        - usar relation_type para dar semántica estructurada
        - usar label como apoyo, no como única semántica
        - mantener consistencia de dirección (upstream → downstream)

    ✔ Posibles mejoras futuras:
        - validar que from_datasource pertenezca a inputs del Artifact
        - validar que to_datasource pertenezca a outputs del Artifact
        - agregar source = manual / automático
        - agregar observaciones más detalladas
        - integrar con lineage visual

    =========================
    """
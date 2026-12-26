from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class Artifact(models.Model):
    """
    ES:
    Representa un proceso, job, tarea o componente operativo que consume,
    transforma, publica o produce uno o más DataSources.

    Un Artifact modela la capa operacional del ecosistema de datos, por ejemplo:

        - ETL
        - pipeline
        - job batch
        - script programado
        - cronjob
        - integración
        - proceso de publicación
        - notebook operativo
        - servicio de sincronización
        - Flujo de sincronización

    Su propósito principal es:
        - representar procesos que usan datos
        - modelar relaciones de entrada y salida
        - habilitar trazabilidad operativa
        - apoyar linaje básico entre activos

    A diferencia de:
        - DataSource → representa el activo de datos
        - DataSourceType → representa el tipo técnico del activo
        - Tag / Classification → describen el activo
        - Artifact → representa el proceso que interactúa con esos activos

    En términos simples:
        - DataSource = qué dato existe
        - Artifact = qué proceso usa o genera ese dato

    Regla conceptual:
        - DataSource = activo catalogado
        - Artifact   = proceso que consume, transforma o produce activos

    EN:
    Represents a process, job, task, or operational component that consumes,
    transforms, publishes, or produces one or more DataSources.
    """

    class Status(models.TextChoices):
        """
        ES:
        Define el estado operativo o administrativo del Artifact.

        CREATED:
            Artefacto registrado o creado, aún disponible para uso.

        DISABLED:
            Suspendido temporalmente o deshabilitado.

        PAUSED:
            Pausado manualmente, pero no eliminado.

        DELETED:
            Borrado lógico. No debería mostrarse en interfaces normales.

        EN:
        Defines the operational or administrative state of the Artifact.
        """
        CREATED = "CREATED", "Creado"
        DISABLED = "DISABLED", "Deshabilitado"
        PAUSED = "PAUSED", "Pausado"
        DELETED = "DELETED", "Eliminado"

    class ArtifactType(models.TextChoices):
        ETL = "ETL"
        ELT = "ELT"
        API = "API"
        STREAM = "STREAM"
        BATCH = "BATCH"
        MANUAL = "MANUAL"
        ML_TRAINING = "ML_TRAINING", "Entrenamiento ML / Fine-tuning"
        RAG_PIPELINE = "RAG_PIPELINE", "Pipeline RAG"
        AI_AGENT = "AI_AGENT", "Agente IA"
        INFERENCE = "INFERENCE", "Inferencia IA"

    name = models.CharField(
        max_length=255,
        help_text=(
            "Nombre principal del Artifact. Debe identificar claramente el proceso "
            "o componente operativo."
        )
    )

    description = models.TextField(
        help_text=(
            "Descripción del Artifact, incluyendo su propósito, comportamiento, "
            "flujo de datos y contexto técnico o funcional."
        )
    )

    git_url = models.URLField(
        blank=True,
        null=True,
        help_text=(
            "URL del repositorio o ubicación del código fuente asociado al Artifact. "
            "Útil para trazabilidad técnica y mantenimiento."
        )
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_artifacts",
        help_text=(
            "Usuario responsable principal del Artifact. "
            "Corresponde al owner funcional o técnico del proceso."
        )
    )

    engine = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text=(
            "Motor, framework o tecnología principal utilizada por el Artifact. "
            "Ejemplo: Prefect, Airflow, Python, dbt, SQL, Bash."
        )
    )

    schedule = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text=(
            "Expresión o descripción de la frecuencia de ejecución del Artifact. "
            "Ejemplo: '0 8 * * *', 'cada 30 minutos', 'manual'."
        )
    )

    inputs = models.ManyToManyField(
        "core.DataSource",
        related_name="as_input_in_artifacts",
        blank=True,
        help_text=(
            "DataSources consumidos como entrada por este Artifact."
        )
    )

    outputs = models.ManyToManyField(
        "core.DataSource",
        related_name="as_output_in_artifacts",
        blank=True,
        help_text=(
            "DataSources producidos o generados como salida por este Artifact."
        )
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.CREATED,
        help_text=(
            "Estado actual del Artifact dentro del catálogo."
        )
    )

    artifact_type = models.CharField(
        max_length=20,
        choices=ArtifactType.choices,
        default=ArtifactType.MANUAL,
        help_text=(
            "Tipo de Artifact dentro del catálogo."
        )
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_artifacts",
        help_text="Usuario que creó el registro del Artifact."
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del Artifact."
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        related_name="updated_artifacts",
        help_text="Último usuario que modificó el Artifact."
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación del Artifact."
    )

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["status"]),
            models.Index(fields=["owner"]),
        ]

    def __str__(self):
        return self.name

    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    ✔ Este modelo representa:
        - procesos
        - jobs
        - pipelines
        - tareas programadas
        - componentes operativos que usan o generan datos

    ✔ Se usa para:
        - trazabilidad operativa
        - linaje básico
        - documentar procesos de datos
        - conectar inputs y outputs

    ✔ Diferencia conceptual clave:

        DataSource = activo de datos
        Artifact   = proceso que usa o produce datos

    ✔ Ejemplo:

        Artifact: "ETL Clientes CRM a DWH"

        Inputs:
            - Base CRM
            - Tabla de parámetros

        Outputs:
            - Tabla clientes consolidada
            - Dataset de clientes para BI

    ✔ Nota:
        Este modelo no representa una ejecución concreta del proceso.
        Representa la definición o registro del proceso.

    ✔ Posible evolución futura:
        - agregar ArtifactRun para ejecuciones concretas
        - agregar ArtifactUserRole para múltiples responsables
        - agregar estado técnico separado de estado administrativo
        - agregar project, environment o instancia

    ✔ Observación sobre inputs/outputs:
        Permiten un linaje simple y práctico sin necesidad de un modelo
        más complejo en una primera versión.

    =========================
    """
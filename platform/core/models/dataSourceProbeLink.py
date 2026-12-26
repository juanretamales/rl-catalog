from django.db import models

class DataSourceProbeLink(models.Model):
    """
    ES:
    Vincula un DataSource del catálogo con un nodo RLProbe y un target específico.
    Permite mantener una conexión persistente para futuras validaciones de salud (Health Check)
    y calidad de datos (Data Quality).
    
    EN:
    Links a catalog DataSource to a RLProbe node and a specific target.
    Allows for persistent connection for future health and quality checks.
    """
    class SyncStatus(models.TextChoices):
        ACTIVE = "ACTIVE", "Activo"
        ORPHANED_IN_SOURCE = "ORPHANED_IN_SOURCE", "No encontrado en fuente (Eliminado)"
        DETACHED = "DETACHED", "Desvinculado"

    datasource = models.OneToOneField(
        'core.DataSource',
        on_delete=models.CASCADE,
        related_name='probe_link',
        help_text="DataSource vinculado a este enlace de Probe."
    )
    
    probe_node = models.ForeignKey(
        'core.RLProbeNode',
        on_delete=models.CASCADE,
        related_name='datasource_links',
        help_text="Nodo de Probe al que está conectado este DataSource."
    )
    
    probe_target = models.CharField(
        max_length=255,
        help_text="Identificador del target dentro del Probe (ej. rl-db-target)."
    )

    source_path = models.CharField(
        max_length=500,
        blank=True,
        default="",
        help_text="Ruta canónica del activo en el motor remoto (ej: mysql-sakila.sakila.film)."
    )

    source_type = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Tipo de objeto en el motor de origen: DATABASE, SCHEMA, TABLE, VIEW, etc."
    )
    
    is_health_check_enabled = models.BooleanField(
        default=True,
        help_text="Indica si se deben ejecutar chequeos de salud sobre este target a través del Probe."
    )

    sync_status = models.CharField(
        max_length=30,
        choices=SyncStatus.choices,
        default=SyncStatus.ACTIVE,
        help_text="Estado del activo respecto a la fuente remota."
    )

    last_synced_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Fecha y hora de última sincronización exitosa desde el Probe."
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del vínculo."
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha de última modificación."
    )

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['probe_target']),
            models.Index(fields=['probe_node', 'source_path']),
            models.Index(fields=['sync_status']),
        ]

    def __str__(self):
        return f"{self.datasource.name} -> Probe: {self.probe_node.name} (Target: {self.probe_target})"

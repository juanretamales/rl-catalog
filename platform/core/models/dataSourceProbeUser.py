from django.db import models
from django.conf import settings

class DataSourceProbeUser(models.Model):
    """
    ES:
    Registra los usuarios (cuentas) observados en un DataSource externo mediante RL Probe.
    Mantiene un historial de cuándo se vio por primera vez y cuándo fue la última vez.
    Permite enlazar (mapear) esta cuenta externa con un usuario interno de RL Catalog.
    
    EN:
    Records users (accounts) observed in an external DataSource via RL Probe.
    Keeps a history of first and last seen timestamps.
    Allows linking (mapping) this external account with an internal RL Catalog user.
    """
    datasource = models.ForeignKey(
        'core.DataSource',
        on_delete=models.CASCADE,
        related_name='probe_users',
        help_text="DataSource donde se observó el usuario."
    )
    
    probe_username = models.CharField(
        max_length=255,
        help_text="Nombre de usuario (cuenta) tal como aparece en el origen de datos."
    )
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='mapped_probe_accounts',
        help_text="Usuario de RL Catalog Plataforma asociado a esta cuenta del probe."
    )
    
    first_seen_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha y hora en que el Probe detectó este usuario por primera vez."
    )
    
    last_seen_at = models.DateTimeField(
        auto_now=True,
        help_text="Fecha y hora de la última vez que el Probe reportó este usuario."
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text="Indica si el usuario seguía existiendo en el origen de datos durante la última revisión."
    )

    class Meta:
        ordering = ['-last_seen_at']
        unique_together = [['datasource', 'probe_username']]
        verbose_name = "DataSource Probe User"
        verbose_name_plural = "DataSource Probe Users"

    def __str__(self):
        status = "Active" if self.is_active else "Inactive"
        return f"{self.probe_username} in {self.datasource.name} ({status})"

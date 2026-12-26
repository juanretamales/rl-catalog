from django.core.validators import FileExtensionValidator
from django.db import models

from core.models.baseAttachment import AbstractAttachment, AbstractAttachmentVersion


class DataSourceAttachment(AbstractAttachment):
    """
    ES:
    Representa una familia lógica de adjuntos asociada a un DataSource.
    Agrupa todas las versiones de un mismo recurso documental conceptual.
    """

    class Purpose(models.TextChoices):
        DOCUMENTATION = "documentation", "Documentación"
        DATA_DICTIONARY = "data_dictionary", "Diccionario de datos"
        SAMPLE = "sample", "Muestra"
        EVIDENCE = "evidence", "Evidencia"
        CONTRACT = "contract", "Contrato"
        IMAGE = "image", "Imagen de apoyo"
        OTHER = "other", "Otro"

    datasource = models.ForeignKey(
        "core.DataSource",
        on_delete=models.CASCADE,
        related_name="attachments",
        help_text="Identifica el activo del catálogo al cual pertenece la familia documental."
    )

    purpose = models.CharField(
        max_length=30,
        choices=Purpose.choices,
        default=Purpose.DOCUMENTATION,
        help_text="Representa la finalidad funcional de este adjunto para el DataSource."
    )

    Status = AbstractAttachmentVersion.Status
    Kind = AbstractAttachmentVersion.Kind

    class Meta:
        # NOTA: unique_datasource_attachment_code queda documentado como PENDIENTE
        # hasta finalizar la resolución manual (Data Migration).
        # El PositiveIntegerField (last_assigned_version_number) ya genera un Check >= 0 en DB.
        pass

    def __str__(self):
        return self.title or self.code or f"DSA Familia #{self.pk}"


class DataSourceAttachmentVersion(AbstractAttachmentVersion):
    """
    ES:
    Representa una versión concreta dentro de una familia de DataSourceAttachment.
    """
    attachment = models.ForeignKey(
        DataSourceAttachment,
        on_delete=models.CASCADE,
        related_name="versions",
        help_text="Familia documental a la que pertenece esta versión."
    )

    file = models.FileField(
        upload_to="datasources/%Y/%m/%d/",
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(
                ["png", "jpg", "jpeg", "webp", "csv", "xls", "xlsx", "pdf", "md"]
            )
        ],
        help_text="Contiene el archivo físico de esta versión."
    )

    external_url = models.URLField(
        blank=True,
        null=True,
        help_text="Enlace externo si el recurso no es almacenado localmente."
    )

    class Meta:
        constraints = [
            # NOTA: unique_dsa_active_version queda documentado como PENDIENTE
            # hasta garantizar que el catálogo haya saneado estados legacy
            
            # NOTA: Restricciones definitivas de vacío (file vs external_url) pendientes de FASE 1
            
            models.UniqueConstraint(
                fields=["attachment", "version_number"],
                name="unique_dsa_version_number"
            ),
            models.CheckConstraint(
                condition=models.Q(version_number__gt=0),
                name="check_dsa_version_number_gt_zero"
            )
        ]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["sha256"]),
        ]

    def __str__(self):
        return self.version_label or f"DSA Versión #{self.version_number}"
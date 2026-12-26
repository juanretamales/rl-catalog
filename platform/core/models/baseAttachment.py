import hashlib
import logging

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

logger = logging.getLogger(__name__)

class AbstractAttachment(models.Model):
    """
    ES:
    Clase base abstracta para familias lógicas de adjuntos.
    Consolida la identidad documental independientemente del activo asociado.
    """
    code = models.SlugField(
        max_length=100,
        blank=True,
        help_text="Identificador estable de la familia lógica de adjuntos dentro del padre."
    )
    title = models.CharField(
        max_length=255,
        blank=True,
        help_text="Nombre legible del recurso o versión presentado al usuario."
    )
    description = models.TextField(
        blank=True,
        help_text="Describe el contenido, alcance o contexto del adjunto."
    )
    last_assigned_version_number = models.PositiveIntegerField(
        default=0,
        help_text="Custodia la secuencia para asignación segura en concurrencia."
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="%(class)s_created",
        help_text="Identifica al usuario que registró la familia documental."
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Indica cuándo se creó el registro de la familia."
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Indica cuándo se modificó la metadata de la familia."
    )

    class Meta:
        abstract = True

    @property
    def attachment_code(self):
        return self.code

    @property
    def active_version(self):
        # Prevent N+1 if prefetched by attachment_utils
        if hasattr(self, 'prefetched_active_versions'):
            return self.prefetched_active_versions[0] if self.prefetched_active_versions else None
        
        # Fallback to query
        if hasattr(self, 'versions'):
            return self.versions.filter(status='ACTIVE').order_by('-version_number').first()
        return None

    @property
    def display_version(self):
        """
        Devuelve la versión ACTIVE si existe; si no, la última versión no eliminada.
        Evita N+1 cuando se usa prefetch `prefetched_non_deleted_versions`.
        """
        av = self.active_version
        if av is not None:
            return av
        if hasattr(self, 'prefetched_non_deleted_versions'):
            return self.prefetched_non_deleted_versions[0] if self.prefetched_non_deleted_versions else None
        if hasattr(self, 'versions'):
            return self.versions.exclude(status='DELETED').order_by('-version_number').first()
        return None

    @property
    def status(self):
        dv = self.display_version
        if dv is not None:
            return dv.status
        if self.pk and hasattr(self, 'versions') and self.versions.filter(status='DELETED').exists():
            return AbstractAttachmentVersion.Status.DELETED
        return AbstractAttachmentVersion.Status.DRAFT

    @property
    def kind(self):
        dv = self.display_version
        return dv.kind if dv else AbstractAttachmentVersion.Kind.OTHER

    def get_kind_display(self):
        dv = self.display_version
        return dv.get_kind_display() if dv else AbstractAttachmentVersion.Kind.OTHER.label

    @property
    def external_url(self):
        dv = self.display_version
        return dv.external_url if dv else None

    @property
    def file(self):
        dv = self.display_version
        return dv.file if dv else None

    @property
    def original_name(self):
        dv = self.display_version
        return dv.original_name if dv else ""

    @property
    def size_bytes(self):
        dv = self.display_version
        return dv.size_bytes if dv else None


class AbstractAttachmentVersion(models.Model):
    """
    ES:
    Clase base abstracta para las versiones concretas de un adjunto.
    Consolida la metadata de contenido, estado y auditoría por versión.
    """
    class Kind(models.TextChoices):
        IMAGE = "image", "Imagen"
        CSV = "csv", "CSV"
        EXCEL = "excel", "Excel"
        PDF = "pdf", "PDF"
        MARKDOWN = "md", "Markdown"
        URL = "url", "Enlace"
        OTHER = "other", "Otro"

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Borrador"
        ACTIVE = "ACTIVE", "Activo"
        OBSOLETE = "OBSOLETE", "Obsoleto"
        DELETED = "DELETED", "Eliminado"

    version_number = models.PositiveIntegerField(
        help_text="Número interno que identifica la posición de la versión."
    )
    version_label = models.CharField(
        max_length=50,
        blank=True,
        help_text="Etiqueta humana libre (ej. 'v1'). Inmutable tras publicación."
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        help_text="Controla el ciclo de vida de la versión."
    )
    kind = models.CharField(
        max_length=20,
        choices=Kind.choices,
        default=Kind.OTHER,
        help_text="Formato técnico del contenido."
    )
    original_name = models.CharField(
        max_length=255,
        blank=True,
        help_text="Nombre histórico original del archivo subido."
    )
    size_bytes = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="Tamaño del archivo en bytes."
    )
    sha256 = models.CharField(
        max_length=64,
        blank=True,
        db_index=True,
        help_text="Huella criptográfica del contenido binario."
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="%(class)s_created",
        help_text="Identifica al usuario que registró la versión."
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Indica cuándo se creó el registro de la versión."
    )

    class Meta:
        abstract = True

    def clean(self):
        super().clean()
        
        has_file = bool(getattr(self, 'file', None))
        has_url = bool(getattr(self, 'external_url', None))

        if has_file and has_url:
            raise ValidationError("No pueden coexistir un archivo local y un enlace externo.")

        has_content = has_file or has_url

        if self.status in [self.Status.ACTIVE, self.Status.OBSOLETE]:
            if not has_content:
                raise ValidationError(f"Una versión en estado {self.status} debe tener exactamente una fuente de contenido.")

    def save(self, *args, **kwargs):
        if self.status not in [self.Status.ACTIVE, self.Status.OBSOLETE]:
            file_field = getattr(self, 'file', None)
            if file_field and hasattr(file_field, 'file') and file_field.file:
                if not self.original_name:
                    self.original_name = file_field.name.split("/")[-1]
                
                try:
                    self.size_bytes = file_field.size
                except Exception as e:
                    logger.error(f"Error obteniendo tamaño del archivo en versión de adjunto: {e}")
                
                # Para evitar re-hashear si no es necesario, podríamos evaluar si el campo file cambió, 
                # pero por simplicidad de iteración 1 limitamos el impacto a los DRAFTs.
                try:
                    file_field.seek(0)
                    file_hash = hashlib.sha256()
                    for chunk in file_field.chunks():
                        file_hash.update(chunk)
                    self.sha256 = file_hash.hexdigest()
                    file_field.seek(0)
                except Exception as e:
                    logger.error(f"Error calculando sha256 en versión de adjunto: {e}")
                    
        self.full_clean()
        super().save(*args, **kwargs)

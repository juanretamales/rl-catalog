from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.core.exceptions import ValidationError

        


# se cancela para una versión a futuro, por que se puede mejorar el diseño y no quedo 
# claro su uso, ya que no se documentaron los requerimientos de donde se usaria, y 
# no quiero agregar algo que despues haya que eliminar o modificar mucho. 
# Ademas, por ahora no hay una necesidad clara de agrupar los artefactos en proyectos, ya que se pueden organizar con tags y dominios de datos.
# class Project(models.Model):
#     # ES: Representa un proyecto que agrupa artefactos y data sources
#     # EN: Represents a project that groups artifacts and data sources
#     name = models.CharField(max_length=255)
#     description = models.TextField()
#     owner = models.ForeignKey(
#         settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
#         related_name='owned_projects'
#     )
#     created_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
#         related_name='created_projects'
#     )
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True,
#         related_name='updated_projects'
#     )
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return self.name

# # Se habilitarpa en el futuro
# class ProjectAttachment(models.Model):
#     class Kind(models.TextChoices):
#         IMAGE = "image", "Imagen"
#         CSV   = "csv", "CSV"
#         EXCEL = "excel", "Excel"
#         OTHER = "other", "Otro"

#     datasource = models.ForeignKey(
#         DataSource, on_delete=models.CASCADE, related_name="attachments"
#     )

#     kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.OTHER)
#     file = models.FileField(
#         upload_to="datasources/%Y/%m/%d/",
#         validators=[FileExtensionValidator(["png","jpg","jpeg","webp","csv","xls","xlsx"])]
#     )

#     title = models.CharField(max_length=255, blank=True)
#     description = models.TextField(blank=True)

#     # útil para evitar duplicados “mismos archivos”
#     original_name = models.CharField(max_length=255, blank=True)
#     size_bytes = models.BigIntegerField(null=True, blank=True)
#     sha256 = models.CharField(max_length=64, blank=True, db_index=True)

#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         indexes = [
#             models.Index(fields=["datasource", "kind"]),
#             models.Index(fields=["sha256"]),
#         ]






# class AuditLog(models.Model):
#     # deshabilitado hasta acordarme que hacia la tabla, ya que django tiene sus logs de admin y auth, y no se si es necesario un log adicional o si se puede usar esos.
#     entity = models.CharField(max_length=255)
#     entity_id = models.PositiveIntegerField()
#     action = models.CharField(max_length=255)
#     actor_admin = models.ForeignKey(
#         settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
#         related_name='audit_logs_as_admin'
#     )
#     diff = models.JSONField()
#     timestamp = models.DateTimeField(auto_now_add=True)

# en esta versión no esta incluyendo esquemas, tablas, triggers, etc. para lanzar la documentación
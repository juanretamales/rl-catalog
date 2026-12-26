from django.contrib import admin
from servicedesk import models
# Register your models here.
admin.site.register(models.Attachment)
admin.site.register(models.AccessRequest)
admin.site.register(models.AccessRequestComment)
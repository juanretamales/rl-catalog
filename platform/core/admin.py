from django.contrib import admin
from core import models
# Register your models here.

admin.site.register(models.DataSourceType)
admin.site.register(models.DataSource)
admin.site.register(models.GovernanceRole)
admin.site.register(models.DataSourceResponsibilityAssignment)
admin.site.register(models.ContributionRole)
admin.site.register(models.DataSourceContribution)
admin.site.register(models.DataSourceAttachment)
admin.site.register(models.ArtifactRole)
admin.site.register(models.Artifact)
admin.site.register(models.DataSourcePermissionGrant)
admin.site.register(models.DataSourcePermissionEvent)
admin.site.register(models.DataSourceRelation)
admin.site.register(models.ArtifactRelation)
admin.site.register(models.VisibilityLevel)

@admin.register(models.User)
class UserAdmin(admin.ModelAdmin):
    search_fields = ['first_name', 'second_name', 'father_lastname', 'mother_lastname', 'username', 'email']
    list_display =  ['username', 'first_name', 'second_name', 'father_lastname', 'mother_lastname',  'email']
    list_filter = ('is_active', 'date_joined', 'is_active', 'is_superuser', 'is_staff')
    list_display_links = ['username']
    list_per_page = 25

@admin.register(models.DataDomain)
class DataDomainAdmin(admin.ModelAdmin):
    search_fields = ['code', 'name']
    list_display = ['code', 'name', 'description','icon']
    list_filter = ('code', 'name')
    list_display_links = ['code']
    list_per_page = 25

@admin.register(models.Organization)
class OrganizationAdmin(admin.ModelAdmin):
    search_fields = ['code', 'name']
    list_display = ['code', 'name','level','status']
    list_filter = ('code', 'name','level','status')
    list_display_links = ['code']
    list_per_page = 25
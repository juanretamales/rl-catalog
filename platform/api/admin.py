from django.contrib import admin
from api import models

# Register your models here.
# # admin.site.register(models.User)
# admin.site.register(models.Tag)
# # admin.site.register(models.Organization)
# # admin.site.register(models.Project)
# # admin.site.register(models.User)
# # admin.site.register(models.DataDomain)

# @admin.register(models.User)
# class UserAdmin(admin.ModelAdmin):
#     search_fields = ['first_name', 'second_name', 'father_lastname', 'mother_lastname', 'username', 'email']
#     list_display =  ['username', 'first_name', 'second_name', 'father_lastname', 'mother_lastname',  'email']
#     list_filter = ('is_active', 'date_joined', 'is_active', 'is_superuser', 'is_staff')
#     list_display_links = ['username']
#     list_per_page = 25

# @admin.register(models.DataDomain)
# class DataDomainAdmin(admin.ModelAdmin):
#     search_fields = ['code', 'name']
#     list_display = ['code', 'name', 'description','icon']
#     list_filter = ('code', 'name')
#     list_display_links = ['code']
#     list_per_page = 25

# @admin.register(models.Organization)
# class OrganizationAdmin(admin.ModelAdmin):
#     search_fields = ['code', 'name']
#     list_display = ['code', 'name','level','status']
#     list_filter = ('code', 'name','level','status')
#     list_display_links = ['code']
#     list_per_page = 25
from rest_framework.permissions import BasePermission

class CanViewDataSource(BasePermission):
    """
    ES: Permiso personalizado para visualizar un DataSource específico.
    EN: Custom permission to view a specific DataSource.
    """
    def has_object_permission(self, request, view, obj):
        return request.user.has_perm(f"{obj._meta.app_label}.view_{obj._meta.model_name}", obj)

class CanChangeDataSourceOrIsTechnicalOwner(BasePermission):
    """
    ES: Permiso para modificar un DataSource o si el usuario es el dueño técnico.
    EN: Permission to modify a DataSource or check if the user is the technical owner.
    """
    def has_object_permission(self, request, view, obj):
        if getattr(obj, "technical_owner_id", None) == request.user.id:
            return True
        return request.user.has_perm(f"{obj._meta.app_label}.change_{obj._meta.model_name}", obj)

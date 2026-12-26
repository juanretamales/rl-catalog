from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdminOrReadOnly(BasePermission):
    """
    Custom permission to only allow admins to edit an object.
    """
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        
        return request.user and request.user.is_staff

from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsLoginEnabled(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and getattr(request.user, "login_habilitado", True))

class CanViewDataSource(BasePermission):
    def has_object_permission(self, request, view, obj):
        # guardian: request.user.has_perm("app.view_datasource", obj)
        return request.user.has_perm(f"{obj._meta.app_label}.view_{obj._meta.model_name}", obj)

class CanChangeDataSourceOrIsTechnicalOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        if getattr(obj, "technical_owner_id", None) == request.user.id:
            return True
        return request.user.has_perm(f"{obj._meta.app_label}.change_{obj._meta.model_name}", obj)


from rest_framework import permissions

class IsStaffOrReadOnly(permissions.BasePermission):
    """
    Solo staff puede modificar/eliminar.
    Lectura permitida a todos.
    """

    def has_permission(self, request, view):
        # Métodos seguros: GET, HEAD, OPTIONS
        if request.method in permissions.SAFE_METHODS:
            return True

        return request.user and request.user.is_staff


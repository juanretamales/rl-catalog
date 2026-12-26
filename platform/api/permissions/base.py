from rest_framework import permissions
from rest_framework.permissions import BasePermission, SAFE_METHODS

class CoreModelPermission(permissions.BasePermission):
    """
    ES:
    Clase de permiso base para los modelos del Core en RL Catalog.
    - Usuarios no autenticados: Acceso denegado (401/403).
    - Usuarios autenticados (normales): Solo lectura (GET/list/retrieve).
    - Staff: Lectura y escritura (create, update, soft delete).
    - Superuser: Lectura y escritura (create, update, soft/hard delete).

    EN:
    Base permission class for Core models in RL Catalog:
    - Anonymous users: Access denied.
    - Authenticated users: Read-only (GET).
    - Staff: Read/write (create, update, soft delete).
    - Superusers: Read/write (create, update, soft/hard delete).
    """

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        if request.method in permissions.SAFE_METHODS:
            return True

        return request.user.is_staff or request.user.is_superuser


class IsAdminOrReadOnly(BasePermission):
    """
    ES: Permite modificar solo a administradores. Lectura para todos.
    EN: Custom permission to only allow admins to edit an object.
    """
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user and request.user.is_staff


class IsLoginEnabled(BasePermission):
    """
    ES: Valida si el usuario tiene login habilitado en el catálogo.
    EN: Checks if the user is authenticated and has login enabled.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and getattr(request.user, "login_habilitado", True))


class IsStaffOrReadOnly(permissions.BasePermission):
    """
    ES: Solo staff puede modificar/eliminar. Lectura permitida a todos.
    EN: Only staff can modify/delete. Read permitted to everyone.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff

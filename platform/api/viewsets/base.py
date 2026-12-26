from rest_framework import viewsets, status
from rest_framework.response import Response
from api.permissions import CoreModelPermission

class CoreModelViewSet(viewsets.ModelViewSet):
    """
    ES:
    ViewSet base para los modelos de Core que implementa:
    1. Permisos basados en rol (CoreModelPermission).
    2. Filtrado automático de registros eliminados (status = 'DELETED').
    3. Soporte para visualización de eliminados (?include_deleted=true) para superusuarios.
    4. Eliminación lógica (soft delete) para Staff, física (hard delete) para Superusuarios (con ?hard=true).
    
    EN:
    Base ViewSet for Core models that implements:
    1. Role-based permissions (CoreModelPermission).
    2. Automatic filtering of deleted records (status = 'DELETED').
    3. Support for viewing deleted records (?include_deleted=true) for superusers.
    4. Logical delete (soft delete) for Staff, physical delete (hard delete) for Superusers (with ?hard=true).
    """
    permission_classes = [CoreModelPermission]

    def get_queryset(self):
        queryset = super().get_queryset()
        model = queryset.model

        # Verificar si el modelo tiene campo de estado y si 'DELETED' es una opción válida
        has_status = 'status' in [f.name for f in model._meta.get_fields()]
        if has_status:
            field = model._meta.get_field('status')
            status_choices = [c[0] for c in getattr(field, 'choices', [])]
            if 'DELETED' in status_choices:
                # Filtrar DELETED a menos que sea superusuario y pase include_deleted=true
                user = self.request.user
                include_deleted = str(self.request.query_params.get('include_deleted', 'false')).lower() in ('true', '1')
                if not (user and user.is_authenticated and user.is_superuser and include_deleted):
                    queryset = queryset.exclude(status='DELETED')
        
        if not queryset.ordered:
            queryset = queryset.order_by('pk')
        return queryset

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        model = self.get_queryset().model
        user = request.user

        # Verificar si el modelo tiene soft-delete
        has_status = 'status' in [f.name for f in model._meta.get_fields()]
        has_deleted_choice = False
        if has_status:
            field = model._meta.get_field('status')
            status_choices = [c[0] for c in getattr(field, 'choices', [])]
            has_deleted_choice = 'DELETED' in status_choices

        is_superuser = user and user.is_superuser
        want_hard = str(request.query_params.get('hard', 'false')).lower() in ('true', '1') or \
                    str(request.query_params.get('hard_delete', 'false')).lower() in ('true', '1')

        # Si no soporta soft delete, siempre se requiere eliminación física
        if not has_deleted_choice:
            if not is_superuser:
                return Response(
                    {"detail": "Este modelo no soporta eliminación lógica y requiere permisos de superusuario para ser eliminado físicamente."},
                    status=status.HTTP_403_FORBIDDEN
                )
            self.perform_destroy(instance)
            return Response(status=status.HTTP_204_NO_CONTENT)

        # Si soporta soft delete y se solicita eliminación física (hard delete)
        if want_hard:
            if not is_superuser:
                return Response(
                    {"detail": "No tiene permisos para realizar una eliminación física (hard delete)."},
                    status=status.HTTP_403_FORBIDDEN
                )
            self.perform_destroy(instance)
            return Response(status=status.HTTP_204_NO_CONTENT)

        # De lo contrario, se realiza eliminación lógica (soft delete)
        instance.status = 'DELETED'
        # Usamos save(update_fields=['status']) para preservar otros campos
        instance.save(update_fields=['status'])
        return Response(status=status.HTTP_204_NO_CONTENT)

def can_access_panel(user) -> bool:
    """
    Indica si un usuario puede acceder al Panel administrativo.

    V1:
    - Requiere usuario autenticado.
    - Requiere is_staff=True.

    Futuro:
    - Reemplazar por permisos funcionales explícitos.
    """
    return user.is_authenticated and user.is_staff

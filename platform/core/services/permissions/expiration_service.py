from django.db import transaction
from django.utils import timezone

from core.models import DataSourcePermissionEvent, DataSourcePermissionGrant


@transaction.atomic
def expire_overdue_permission_grants(now=None) -> int:
    """
    Transiciona atómicamente todos los DataSourcePermissionGrant en estado ACTIVE
    cuya fecha valid_until sea estrictamente menor a `now` hacia el estado EXPIRED,
    registrando un DataSourcePermissionEvent(EXPIRE) por cada grant expirado.

    Retorna la cantidad de grants expirados.
    """
    reference_time = now or timezone.now()

    overdue_grants = list(
        DataSourcePermissionGrant.objects.select_for_update()
        .filter(
            status=DataSourcePermissionGrant.Status.ACTIVE,
            valid_until__isnull=False,
            valid_until__lt=reference_time,
        )
        .order_by("pk")
    )

    if not overdue_grants:
        return 0

    events_to_create = []
    for grant in overdue_grants:
        prev_status = grant.status
        grant.status = DataSourcePermissionGrant.Status.EXPIRED
        grant.expired_at = reference_time
        grant.save(update_fields=["status", "expired_at", "changed_at"])

        events_to_create.append(
            DataSourcePermissionEvent(
                grant=grant,
                event_type=DataSourcePermissionEvent.EventType.EXPIRE,
                actor=None,
                timestamp=reference_time,
                prev_status=prev_status,
                new_status=DataSourcePermissionGrant.Status.EXPIRED,
                prev_valid_until=grant.valid_until,
                new_valid_until=grant.valid_until,
                reason="Expiración automática por vencimiento de valid_until.",
            )
        )

    DataSourcePermissionEvent.objects.bulk_create(events_to_create)
    return len(overdue_grants)

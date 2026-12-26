from django.utils import timezone
from django.db import transaction
from django.db.models import Q
from core.models import (
    DataSourcePermissionEvent,
    DataSourcePermissionGrant,
    DataSourceResponsibilityAssignment,
    GovernanceGroupMember,
)
from servicedesk.models import AccessRequest

def is_valid_reviewer(user, datasource):
    if user.is_staff:
        return True

    now = timezone.now()
    has_responsibility = (
        DataSourceResponsibilityAssignment.objects.filter(
            datasource=datasource,
            user=user,
            role__code__in=['DATA_OWNER', 'DATA_STEWARD'],
            revoked_at__isnull=True,
            valid_from__lte=now,
        )
        .filter(Q(valid_until__isnull=True) | Q(valid_until__gte=now))
        .exists()
    )
    if has_responsibility:
        return True

    return GovernanceGroupMember.objects.active(at=now).filter(
        user=user,
        is_chair=True,
    ).exists()


@transaction.atomic
def approve_access_request(access_request, reviewer, comment=None, provisioned_account=None, valid_until=None):
    if not is_valid_reviewer(reviewer, access_request.datasource):
        raise PermissionError("User is not a valid reviewer for this DataSource.")

    now = timezone.now()
    if valid_until is not None and valid_until < now:
        raise ValueError("valid_until cannot be earlier than the approval timestamp.")

    level_mapping = {
        AccessRequest.Level.READER: DataSourcePermissionGrant.Permission.READ,
        AccessRequest.Level.EDITOR: DataSourcePermissionGrant.Permission.WRITE,
        AccessRequest.Level.ADMIN: DataSourcePermissionGrant.Permission.ADMIN,
    }

    permission_level = level_mapping.get(access_request.requested_level, DataSourcePermissionGrant.Permission.READ)

    access_request.status = AccessRequest.Status.APPROVED
    access_request.reviewed_by = reviewer
    access_request.reviewed_at = now
    if comment:
        access_request.review_comment = comment
    if provisioned_account:
        access_request.provisioned_account = provisioned_account
    access_request.save()

    reason_text = f"Granted via AccessRequest #{access_request.id}"
    if provisioned_account:
        reason_text += f" (Provisioned Account: {provisioned_account})"

    grant, created = DataSourcePermissionGrant.objects.get_or_create(
        datasource=access_request.datasource,
        subject_user=access_request.target_user,
        permission=permission_level,
        status=DataSourcePermissionGrant.Status.ACTIVE,
        defaults={
            'valid_from': now,
            'valid_until': valid_until,
            'granted_by': reviewer,
            'reason': reason_text,
        },
    )

    prev_valid_until = grant.valid_until
    if not created and valid_until is not None and grant.valid_until != valid_until:
        grant.valid_until = valid_until
        grant.save(update_fields=['valid_until', 'changed_at'])

    DataSourcePermissionEvent.objects.create(
        grant=grant,
        event_type=DataSourcePermissionEvent.EventType.GRANT if created else DataSourcePermissionEvent.EventType.CHANGE,
        actor=reviewer,
        timestamp=now,
        new_status=DataSourcePermissionGrant.Status.ACTIVE,
        prev_valid_until=None if created else prev_valid_until,
        new_valid_until=grant.valid_until,
        reason=reason_text,
    )

    return access_request

def reject_access_request(access_request, reviewer, comment=None):
    if not is_valid_reviewer(reviewer, access_request.datasource):
        raise PermissionError("User is not a valid reviewer for this DataSource.")

    now = timezone.now()
    access_request.status = AccessRequest.Status.REJECTED
    access_request.reviewed_by = reviewer
    access_request.reviewed_at = now
    if comment:
        access_request.review_comment = comment
    access_request.save()
    return access_request

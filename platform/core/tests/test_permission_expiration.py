from datetime import timedelta
from io import StringIO

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone

from core.models import (
    DataSource,
    DataSourcePermissionEvent,
    DataSourcePermissionGrant,
    DataSourceType,
    GovernanceGroup,
    GovernanceGroupMember,
)
from core.services.permissions import expire_overdue_permission_grants
from servicedesk.models import AccessRequest
from servicedesk.services.access_request_service import approve_access_request

User = get_user_model()


@pytest.mark.django_db
class TestPermissionExpiration:
    def _create_datasource(self, code="ds-exp", created_by=None):
        if created_by is None:
            created_by = User.objects.create_user(username=f"owner_{code}", password="pw")
        ds_type = DataSourceType.objects.create(code=f"TYPE_{code}", name="PostgreSQL")
        return DataSource.objects.create(
            code=code,
            name=f"DataSource {code}",
            data_source_type=ds_type,
            created_by=created_by,
        )

    def test_expire_overdue_permission_grants(self):
        now = timezone.now()
        ds = self._create_datasource("ds-1")
        user_overdue = User.objects.create_user(username="u_overdue", password="pw")
        user_valid = User.objects.create_user(username="u_valid", password="pw")
        user_indefinite = User.objects.create_user(username="u_indef", password="pw")
        user_revoked = User.objects.create_user(username="u_revoked", password="pw")

        overdue_grant = DataSourcePermissionGrant.objects.create(
            datasource=ds,
            subject_user=user_overdue,
            permission=DataSourcePermissionGrant.Permission.READ,
            status=DataSourcePermissionGrant.Status.ACTIVE,
            valid_from=now - timedelta(days=5),
            valid_until=now - timedelta(minutes=10),
        )
        valid_grant = DataSourcePermissionGrant.objects.create(
            datasource=ds,
            subject_user=user_valid,
            permission=DataSourcePermissionGrant.Permission.READ,
            status=DataSourcePermissionGrant.Status.ACTIVE,
            valid_from=now - timedelta(days=1),
            valid_until=now + timedelta(days=5),
        )
        indefinite_grant = DataSourcePermissionGrant.objects.create(
            datasource=ds,
            subject_user=user_indefinite,
            permission=DataSourcePermissionGrant.Permission.READ,
            status=DataSourcePermissionGrant.Status.ACTIVE,
            valid_from=now - timedelta(days=1),
            valid_until=None,
        )
        revoked_grant = DataSourcePermissionGrant.objects.create(
            datasource=ds,
            subject_user=user_revoked,
            permission=DataSourcePermissionGrant.Permission.READ,
            status=DataSourcePermissionGrant.Status.REVOKED,
            valid_from=now - timedelta(days=5),
            valid_until=now - timedelta(days=1),
            revoked_at=now - timedelta(days=2),
        )

        expired_count = expire_overdue_permission_grants(now=now)
        assert expired_count == 1

        overdue_grant.refresh_from_db()
        valid_grant.refresh_from_db()
        indefinite_grant.refresh_from_db()
        revoked_grant.refresh_from_db()

        assert overdue_grant.status == DataSourcePermissionGrant.Status.EXPIRED
        assert overdue_grant.expired_at == now
        assert valid_grant.status == DataSourcePermissionGrant.Status.ACTIVE
        assert indefinite_grant.status == DataSourcePermissionGrant.Status.ACTIVE
        assert revoked_grant.status == DataSourcePermissionGrant.Status.REVOKED

        events = DataSourcePermissionEvent.objects.filter(
            grant=overdue_grant,
            event_type=DataSourcePermissionEvent.EventType.EXPIRE,
        )
        assert events.count() == 1
        event = events.first()
        assert event.prev_status == DataSourcePermissionGrant.Status.ACTIVE
        assert event.new_status == DataSourcePermissionGrant.Status.EXPIRED

    def test_expire_permissions_management_command(self):
        now = timezone.now()
        ds = self._create_datasource("ds-cmd")
        user = User.objects.create_user(username="u_cmd", password="pw")
        grant = DataSourcePermissionGrant.objects.create(
            datasource=ds,
            subject_user=user,
            permission=DataSourcePermissionGrant.Permission.READ,
            status=DataSourcePermissionGrant.Status.ACTIVE,
            valid_from=now - timedelta(days=2),
            valid_until=now - timedelta(minutes=1),
        )

        out = StringIO()
        call_command("expire_permissions", stdout=out)
        assert "Expired 1 overdue permission grant(s)." in out.getvalue()

        grant.refresh_from_db()
        assert grant.status == DataSourcePermissionGrant.Status.EXPIRED

    def test_time_bound_access_request_approval_by_governance_chair(self):
        now = timezone.now()
        ds = self._create_datasource("ds-ar")
        requester = User.objects.create_user(username="ar_requester", password="pw")
        chair = User.objects.create_user(username="ar_chair", password="pw")

        group = GovernanceGroup.objects.create(
            code="stewardship-ar",
            name="Stewardship",
            committee_type=GovernanceGroup.CommitteeType.DAMA_STEWARDSHIP,
        )
        GovernanceGroupMember.objects.create(group=group, user=chair, is_chair=True)

        req = AccessRequest.objects.create(
            datasource=ds,
            requester=requester,
            target_user=requester,
            requested_level=AccessRequest.Level.READER,
            justification="Temporal analytics access",
        )
        valid_until = now + timedelta(days=7)

        approve_access_request(req, reviewer=chair, comment="Aprobado 7 días", valid_until=valid_until)

        grant = DataSourcePermissionGrant.objects.get(
            datasource=ds,
            subject_user=requester,
            status=DataSourcePermissionGrant.Status.ACTIVE,
        )
        assert grant.valid_until == valid_until

        event = DataSourcePermissionEvent.objects.get(grant=grant)
        assert event.new_valid_until == valid_until

        with pytest.raises(ValueError):
            req_past = AccessRequest.objects.create(
                datasource=ds,
                requester=requester,
                target_user=requester,
                requested_level=AccessRequest.Level.EDITOR,
                justification="Past date",
            )
            approve_access_request(
                req_past,
                reviewer=chair,
                valid_until=now - timedelta(days=1),
            )

from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone
from rest_framework.test import APIClient

from core.models import (
    DataSource,
    DataSourceType,
    GovernanceGroup,
    GovernanceGroupMember,
    GovernanceRole,
)
from servicedesk.services.access_request_service import is_valid_reviewer

User = get_user_model()


@pytest.mark.django_db
class TestGovernanceGroups:
    def test_governance_group_and_active_member_queryset(self):
        now = timezone.now()
        user_active = User.objects.create_user(username="chair_user", password="pw")
        user_revoked = User.objects.create_user(username="revoked_user", password="pw")
        user_expired = User.objects.create_user(username="expired_user", password="pw")
        user_future = User.objects.create_user(username="future_user", password="pw")
        user_disabled_grp = User.objects.create_user(username="disabled_grp_user", password="pw")

        role = GovernanceRole.objects.create(code="STEWARD", name="Data Steward")
        active_group = GovernanceGroup.objects.create(
            code="dama-stewardship",
            name="Comité DAMA Stewardship",
            committee_type=GovernanceGroup.CommitteeType.DAMA_STEWARDSHIP,
            status=GovernanceGroup.Status.ACTIVE,
        )
        disabled_group = GovernanceGroup.objects.create(
            code="legacy-committee",
            name="Comité Deshabilitado",
            committee_type=GovernanceGroup.CommitteeType.CUSTOM,
            status=GovernanceGroup.Status.DISABLED,
        )

        m_active = GovernanceGroupMember.objects.create(
            group=active_group,
            user=user_active,
            role=role,
            is_chair=True,
            valid_from=now - timedelta(days=1),
        )
        GovernanceGroupMember.objects.create(
            group=active_group,
            user=user_revoked,
            revoked_at=now - timedelta(hours=1),
        )
        GovernanceGroupMember.objects.create(
            group=active_group,
            user=user_expired,
            valid_from=now - timedelta(days=10),
            valid_until=now - timedelta(days=1),
        )
        GovernanceGroupMember.objects.create(
            group=active_group,
            user=user_future,
            valid_from=now + timedelta(days=2),
        )
        GovernanceGroupMember.objects.create(
            group=disabled_group,
            user=user_disabled_grp,
            is_chair=True,
        )

        active_ids = list(GovernanceGroupMember.objects.active(at=now).values_list("id", flat=True))
        assert active_ids == [m_active.id]
        assert m_active.is_active is True

    def test_member_valid_until_before_valid_from_raises(self):
        now = timezone.now()
        user = User.objects.create_user(username="bad_dates_user", password="pw")
        group = GovernanceGroup.objects.create(
            code="ethics-ai",
            name="Comité Ética IA",
            committee_type=GovernanceGroup.CommitteeType.ETHICS_AI,
        )
        member = GovernanceGroupMember(
            group=group,
            user=user,
            valid_from=now,
            valid_until=now - timedelta(hours=1),
        )
        with pytest.raises(ValidationError):
            member.full_clean()

    def test_is_valid_reviewer_supports_active_governance_chair(self):
        chair = User.objects.create_user(username="dama_chair", password="pw")
        non_chair = User.objects.create_user(username="dama_member", password="pw")
        revoked_chair = User.objects.create_user(username="revoked_chair", password="pw")

        group = GovernanceGroup.objects.create(
            code="data-owners",
            name="Comité Data Owners",
            committee_type=GovernanceGroup.CommitteeType.DATA_OWNERS,
        )
        GovernanceGroupMember.objects.create(group=group, user=chair, is_chair=True)
        GovernanceGroupMember.objects.create(group=group, user=non_chair, is_chair=False)
        GovernanceGroupMember.objects.create(
            group=group,
            user=revoked_chair,
            is_chair=True,
            revoked_at=timezone.now() - timedelta(minutes=5),
        )

        ds_type = DataSourceType.objects.create(code="POSTGRES", name="PostgreSQL")
        ds = DataSource.objects.create(
            code="crm-db",
            name="CRM DB",
            data_source_type=ds_type,
            created_by=chair,
        )

        assert is_valid_reviewer(chair, ds) is True
        assert is_valid_reviewer(non_chair, ds) is False
        assert is_valid_reviewer(revoked_chair, ds) is False

    def test_governance_group_api_endpoints(self):
        staff_user = User.objects.create_user(
            username="api_staff", password="pw", is_staff=True, is_superuser=True
        )
        client = APIClient()
        client.force_authenticate(user=staff_user)

        resp = client.post(
            "/api/governancegroups/",
            {
                "code": "security-committee",
                "name": "Comité de Seguridad",
                "committee_type": "SECURITY",
                "status": "ACTIVE",
            },
            format="json",
        )
        assert resp.status_code == 201
        group_id = resp.data["id"]

        member_resp = client.post(
            "/api/governancegroupmembers/",
            {
                "group": group_id,
                "user": staff_user.id,
                "is_chair": True,
            },
            format="json",
        )
        assert member_resp.status_code == 201
        assert member_resp.data["is_active"] is True

        list_resp = client.get("/api/governancegroups/")
        assert list_resp.status_code == 200
        assert len(list_resp.data["results"]) == 1

"""Isolated functional UI and workflow tests for ServiceDesk (Lote 2E)."""

import pytest
from django.urls import reverse
from core.models import (
    DataSource,
    DataSourcePermissionGrant,
    DataSourceResponsibilityAssignment,
    DataSourceType,
    GovernanceRole,
    User,
    VisibilityLevel,
)
from servicedesk.models import AccessRequest


@pytest.fixture
def servicedesk_env(db):
    requester = User.objects.create_user(
        username="sd_requester",
        email="req@rl.local",
        password="Password123!",
        login_habilitado=True,
    )
    owner = User.objects.create_user(
        username="sd_owner",
        email="owner@rl.local",
        password="Password123!",
        is_staff=True,
        login_habilitado=True,
    )
    vis = VisibilityLevel.objects.create(code="INT_SD", name="Interno")
    ds_type = DataSourceType.objects.create(code="pg_sd", name="PostgreSQL")
    ds = DataSource.objects.create(
        code="DS-SD-01",
        name="Finanzas Sensibles",
        status=DataSource.Status.PUBLISHED,
        data_source_type=ds_type,
        visibility_level=vis,
        created_by=owner,
    )
    owner_role, _ = GovernanceRole.objects.get_or_create(
        code="DATA_OWNER", defaults={"name": "Data Owner"}
    )
    DataSourceResponsibilityAssignment.objects.create(
        datasource=ds, user=owner, role=owner_role
    )
    return {"requester": requester, "owner": owner, "ds": ds}


@pytest.mark.django_db
class TestServiceDeskWorkflow:
    def test_servicedesk_requires_login(self, client):
        assert client.get(reverse("servicedesk:request_list")).status_code == 302
        assert client.get(reverse("servicedesk:request_create")).status_code == 302

    def test_requester_creates_request_and_cannot_self_approve(self, client, servicedesk_env):
        requester = servicedesk_env["requester"]
        ds = servicedesk_env["ds"]

        client.force_login(requester)
        create_url = reverse("servicedesk:request_create")
        assert client.get(create_url).status_code == 200
        assert client.get(f"{create_url}?datasource={ds.code}").status_code == 200

        resp = client.post(
            create_url,
            {
                "datasource": ds.id,
                "requested_level": AccessRequest.Level.READER,
                "justification": "Necesito consultar métricas mensuales de tesorería.",
            },
        )
        assert resp.status_code == 302
        req = AccessRequest.objects.get(datasource=ds, requester=requester)
        assert req.status == AccessRequest.Status.REQUESTED

        # Requester sees it in list and detail
        resp_list = client.get(reverse("servicedesk:request_list"))
        assert resp_list.status_code == 200
        assert req in list(resp_list.context["my_requests"])

        detail_url = reverse("servicedesk:request_detail", kwargs={"pk": req.pk})
        resp_detail = client.get(detail_url)
        assert resp_detail.status_code == 200
        assert resp_detail.context["can_review"] is False

        # Requester cannot approve own request
        resp_try = client.post(detail_url, {"action": "approve", "review_comment": "Auto"})
        assert resp_try.status_code == 302
        req.refresh_from_db()
        assert req.status == AccessRequest.Status.REQUESTED

    def test_owner_approves_and_generates_permission_grant(self, client, servicedesk_env):
        requester = servicedesk_env["requester"]
        owner = servicedesk_env["owner"]
        ds = servicedesk_env["ds"]

        req = AccessRequest.objects.create(
            datasource=ds,
            requester=requester,
            target_user=requester,
            requested_level=AccessRequest.Level.READER,
            justification="Análisis financiero trimestral",
            status=AccessRequest.Status.REQUESTED,
        )

        client.force_login(owner)
        resp_list = client.get(reverse("servicedesk:request_list"))
        assert req in list(resp_list.context["pending_reviews"])

        detail_url = reverse("servicedesk:request_detail", kwargs={"pk": req.pk})
        resp_detail = client.get(detail_url)
        assert resp_detail.status_code == 200
        assert resp_detail.context["can_review"] is True

        resp_approve = client.post(
            detail_url,
            {
                "action": "approve",
                "review_comment": "Aprobado por Data Owner.",
                "provisioned_account": "fin_reader_01",
            },
        )
        assert resp_approve.status_code == 302
        req.refresh_from_db()
        assert req.status == AccessRequest.Status.APPROVED
        assert DataSourcePermissionGrant.objects.filter(
            datasource=ds, subject_user=requester
        ).exists()

    def test_owner_rejects_request(self, client, servicedesk_env):
        requester = servicedesk_env["requester"]
        owner = servicedesk_env["owner"]
        ds = servicedesk_env["ds"]

        req = AccessRequest.objects.create(
            datasource=ds,
            requester=requester,
            target_user=requester,
            requested_level=AccessRequest.Level.ADMIN,
            justification="Sin justificación suficiente",
            status=AccessRequest.Status.REQUESTED,
        )

        client.force_login(owner)
        detail_url = reverse("servicedesk:request_detail", kwargs={"pk": req.pk})
        resp_reject = client.post(
            detail_url,
            {"action": "reject", "review_comment": "Nivel excesivo para el perfil."},
        )
        assert resp_reject.status_code == 302
        req.refresh_from_db()
        assert req.status == AccessRequest.Status.REJECTED

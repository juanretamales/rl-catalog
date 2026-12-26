"""Isolated functional UI tests for Panel ProbeNodes, Probe Users, Artifacts, and Lineage (Lote 2A-2B)."""

import json
from unittest.mock import patch, MagicMock
import pytest
from django.urls import reverse

from core.models import (
    Artifact,
    DataSource,
    DataSourceRelation,
    DataSourceType,
    RLProbeNode,
    User,
    VisibilityLevel,
)


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="probe_admin",
        email="probe_admin@rl.local",
        password="Password123!",
        is_staff=True,
        is_superuser=True,
        login_habilitado=True,
    )


@pytest.fixture
def regular_user(db):
    return User.objects.create_user(
        username="probe_regular",
        email="probe_reg@rl.local",
        password="Password123!",
        is_staff=False,
        is_superuser=False,
        login_habilitado=True,
    )


@pytest.fixture
def sample_catalog(db, staff_user):
    vis = VisibilityLevel.objects.create(code="PUB_T", name="Público Test")
    ds_type = DataSourceType.objects.create(code="pg_t", name="PostgreSQL Test")
    ds1 = DataSource.objects.create(
        code="DS-LIN-01",
        name="Origen Ventas",
        status=DataSource.Status.PUBLISHED,
        data_source_type=ds_type,
        visibility_level=vis,
        created_by=staff_user,
    )
    ds2 = DataSource.objects.create(
        code="DS-LIN-02",
        name="Destino BI",
        status=DataSource.Status.PUBLISHED,
        data_source_type=ds_type,
        visibility_level=vis,
        created_by=staff_user,
    )
    art = Artifact.objects.create(
        name="ETL Ventas Diario",
        description="Pipeline de prueba",
        status=Artifact.Status.CREATED,
        owner=staff_user,
        created_by=staff_user,
    )
    return {"ds1": ds1, "ds2": ds2, "art": art, "vis": vis, "ds_type": ds_type}


@pytest.mark.django_db
class TestPanelProbeNodes:
    def test_probenodes_require_staff(self, client, regular_user):
        assert client.get(reverse("panel_probenodes")).status_code == 302
        client.force_login(regular_user)
        assert client.get(reverse("panel_probenodes")).status_code == 302

    @patch("panel.views.probenode_views.validate_probe_health", return_value=(True, "Probe is ready"))
    def test_probenode_crud_and_health_mocked(self, mock_health, client, staff_user):
        client.force_login(staff_user)

        assert client.get(reverse("panel_probenodes")).status_code == 200
        assert client.get(reverse("panel_probenode_create")).status_code == 200

        # Validation error when empty
        resp_bad = client.post(reverse("panel_probenode_create"), {"code": ""})
        assert resp_bad.status_code == 200
        assert not RLProbeNode.objects.exists()

        # Valid create
        resp_ok = client.post(
            reverse("panel_probenode_create"),
            {
                "code": "probe-fin-01",
                "name": "Probe Finanzas",
                "base_url": "http://127.0.0.1:9187",
                "probe_id": "probe-fin-01",
                "key_id": "key-v1",
                "status": RLProbeNode.Status.ACTIVE,
            },
        )
        assert resp_ok.status_code == 302
        node = RLProbeNode.objects.get(code="probe-fin-01")
        mock_health.assert_called_once()

        # Search in list
        resp_list = client.get(reverse("panel_probenodes"), {"search": "Finanzas"})
        assert resp_list.status_code == 200
        assert len(list(resp_list.context["nodes"])) == 1

        # Health check redirect
        resp_hc = client.get(reverse("panel_probenode_health_check", kwargs={"node_id": node.id}))
        assert resp_hc.status_code == 302

        # Edit
        edit_url = reverse("panel_probenode_edit", kwargs={"node_id": node.id})
        assert client.get(edit_url).status_code == 200
        resp_edit = client.post(
            edit_url,
            {
                "code": "probe-fin-01",
                "name": "Probe Finanzas Editado",
                "base_url": "http://127.0.0.1:9187",
                "probe_id": "probe-fin-01",
                "key_id": "key-v2",
                "status": RLProbeNode.Status.ACTIVE,
            },
        )
        assert resp_edit.status_code == 302
        node.refresh_from_db()
        assert node.name == "Probe Finanzas Editado"

        # Explore mocked
        with patch("panel.views.probenode_views.ProbeClient") as mock_cls:
            mock_inst = MagicMock()
            mock_inst.get_targets.return_value = {"targets": [{"id": "pg-prod"}]}
            mock_inst.query.return_value = {"results": {"catalog": {"databases": []}}}
            mock_cls.return_value = mock_inst

            resp_exp = client.get(reverse("panel_probenode_explore", kwargs={"node_id": node.id}))
            assert resp_exp.status_code == 200
            assert len(resp_exp.context["targets"]) == 1

            resp_api = client.get(
                reverse(
                    "panel_probenode_explore_target_api",
                    kwargs={"node_id": node.id, "target_name": "pg-prod"},
                )
            )
            assert resp_api.status_code == 200
            assert resp_api.json()["status"] == "success"

        # Import endpoint rejects GET with 405
        resp_get_imp = client.get(
            reverse(
                "panel_probenode_import_database_api",
                kwargs={"node_id": node.id, "target_name": "pg-prod"},
            )
        )
        assert resp_get_imp.status_code == 405

        # Delete
        del_url = reverse("panel_probenode_delete", kwargs={"node_id": node.id})
        assert client.get(del_url).status_code == 200
        assert client.post(del_url).status_code == 302
        assert not RLProbeNode.objects.filter(id=node.id).exists()

    @patch("panel.views.probenode_views.validate_probe_health", return_value=(False, "Connection refused"))
    def test_probenode_create_blocked_when_unhealthy(self, mock_health, client, staff_user):
        client.force_login(staff_user)
        resp = client.post(
            reverse("panel_probenode_create"),
            {
                "code": "probe-down",
                "name": "Probe Down",
                "base_url": "http://127.0.0.1:9999",
                "probe_id": "probe-down",
                "key_id": "key-v1",
            },
        )
        assert resp.status_code == 200
        assert not RLProbeNode.objects.filter(code="probe-down").exists()


@pytest.mark.django_db
class TestPanelArtifactsAndLineage:
    def test_panel_artifacts_access_and_search(self, client, staff_user, regular_user, sample_catalog):
        url = reverse("panel_artifacts")
        assert client.get(url).status_code == 302

        client.force_login(regular_user)
        assert client.get(url).status_code == 302

        client.force_login(staff_user)
        resp = client.get(url, {"search": "Ventas"})
        assert resp.status_code == 200
        assert "panel/catalog/artifact_list.html" in [t.name for t in resp.templates]
        assert len(list(resp.context["artifacts"])) == 1

    def test_panel_lineage_global_and_edge_mutations(self, client, staff_user, regular_user, sample_catalog):
        ds1 = sample_catalog["ds1"]
        ds2 = sample_catalog["ds2"]
        art = sample_catalog["art"]

        # Regular user cannot access or mutate lineage
        client.force_login(regular_user)
        assert client.get(reverse("panel_lineage_global")).status_code == 302
        resp_forbid = client.post(
            reverse("panel_lineage_save_edge"),
            data=json.dumps({"source": f"ds-{ds1.code}", "target": f"ds-{ds2.code}"}),
            content_type="application/json",
        )
        assert resp_forbid.status_code == 403

        # Staff can view and save DS -> DS edge
        client.force_login(staff_user)
        resp_view = client.get(reverse("panel_lineage_global"))
        assert resp_view.status_code == 200
        assert "panel/lineage/panel_lineage_global.html" in [t.name for t in resp_view.templates]

        resp_save = client.post(
            reverse("panel_lineage_save_edge"),
            data=json.dumps({"source": f"ds-{ds1.code}", "target": f"ds-{ds2.code}"}),
            content_type="application/json",
        )
        assert resp_save.status_code == 200
        assert DataSourceRelation.objects.filter(from_datasource=ds1, to_datasource=ds2).exists()

        # Artifact -> Artifact rejected with 400
        resp_bad = client.post(
            reverse("panel_lineage_save_edge"),
            data=json.dumps({"source": f"art-{art.id}", "target": f"art-{art.id}"}),
            content_type="application/json",
        )
        assert resp_bad.status_code == 400

        # Delete edge
        resp_del = client.post(
            reverse("panel_lineage_delete_edge"),
            data=json.dumps({"source": f"ds-{ds1.code}", "target": f"ds-{ds2.code}"}),
            content_type="application/json",
        )
        assert resp_del.status_code == 200
        assert not DataSourceRelation.objects.filter(from_datasource=ds1, to_datasource=ds2).exists()

    def test_probe_users_view_redirects_when_unlinked_and_blocks_regular(
        self, client, staff_user, regular_user, sample_catalog
    ):
        ds1 = sample_catalog["ds1"]
        url = reverse("panel_datasource_probe_users", kwargs={"code": ds1.code})

        client.force_login(regular_user)
        resp_reg = client.get(url)
        assert resp_reg.status_code == 200
        assert "portal/acceso_denegado.html" in [t.name for t in resp_reg.templates]

        client.force_login(staff_user)
        resp_staff = client.get(url)
        assert resp_staff.status_code == 302

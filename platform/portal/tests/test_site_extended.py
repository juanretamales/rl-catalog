"""Isolated functional UI tests for previously uncovered Site views (Lote 2D)."""

import pytest
from django.urls import reverse
from core.models import (
    Artifact,
    DataDomain,
    DataSource,
    DataSourceType,
    Glossary,
    GlossaryTerm,
    Organization,
    User,
    VisibilityLevel,
)


@pytest.fixture
def site_fixtures(db):
    user = User.objects.create_user(
        username="site_reader",
        email="reader@rl.local",
        password="Password123!",
        login_habilitado=True,
    )
    vis_pub = VisibilityLevel.objects.create(code="PUB", name="Público")
    vis_res = VisibilityLevel.objects.create(code="RES", name="Restringido")
    ds_type = DataSourceType.objects.create(code="pg_site", name="PostgreSQL")
    org = Organization.objects.create(code="ORG-S", name="Dirección Analítica")
    dom = DataDomain.objects.create(code="DOM-S", name="Clientes Globales")
    glos = Glossary.objects.create(name="Glosario Negocio", status=Glossary.Status.ACTIVE)
    term = GlossaryTerm.objects.create(
        glossary=glos,
        name="Cliente Activo",
        definition="Cliente con transacciones vigentes",
        status=GlossaryTerm.Status.ACTIVE,
    )
    ds_pub = DataSource.objects.create(
        code="DS-SITE-PUB",
        name="Maestro Clientes Público",
        description="Dataset visible en búsqueda",
        status=DataSource.Status.PUBLISHED,
        data_source_type=ds_type,
        visibility_level=vis_pub,
        created_by=user,
    )
    ds_res = DataSource.objects.create(
        code="DS-SITE-RES",
        name="Maestro Clientes Secreto",
        description="Dataset restringido",
        status=DataSource.Status.PUBLISHED,
        data_source_type=ds_type,
        visibility_level=vis_res,
        created_by=user,
    )
    art = Artifact.objects.create(
        name="Pipeline Clientes Diario",
        description="Carga **diaria** de clientes.",
        status=Artifact.Status.CREATED,
        owner=user,
        created_by=user,
    )
    art.inputs.add(ds_pub)
    return {
        "user": user,
        "ds_pub": ds_pub,
        "ds_res": ds_res,
        "art": art,
        "org": org,
        "dom": dom,
        "term": term,
    }


@pytest.mark.django_db
class TestSiteExtendedViews:
    def test_global_search_respects_visibility_and_matches_entities(self, client, site_fixtures):
        resp = client.get(reverse("global_search"), {"q": "Clientes"})
        assert resp.status_code == 200
        assert "portal/site/catalog/search_results.html" in [t.name for t in resp.templates]
        ds_codes = [d.code for d in resp.context["results"]["datasources"]]
        assert "DS-SITE-PUB" in ds_codes
        assert "DS-SITE-RES" not in ds_codes
        assert resp.context["results"]["total"] >= 2

    def test_site_artifacts_list_detail_and_404(self, client, site_fixtures):
        art = site_fixtures["art"]
        resp_list = client.get(reverse("artifact_list"), {"search": "Clientes"})
        assert resp_list.status_code == 200
        assert "portal/site/catalog/artifact_list.html" in [t.name for t in resp_list.templates]
        assert len(list(resp_list.context["artifacts"])) == 1

        resp_detail = client.get(reverse("artifact_detail", kwargs={"pk": art.pk}))
        assert resp_detail.status_code == 200
        assert "portal/site/catalog/artifact_detail.html" in [t.name for t in resp_detail.templates]
        assert "<strong>diaria</strong>" in resp_detail.context["content_html"]

        assert client.get(reverse("artifact_detail", kwargs={"pk": 999999})).status_code == 404

    def test_site_datasource_governance_and_permissions_pages(self, client, site_fixtures):
        ds_pub = site_fixtures["ds_pub"]
        client.force_login(site_fixtures["user"])

        resp_gov = client.get(reverse("datasource_governance_view", kwargs={"code": ds_pub.code}))
        assert resp_gov.status_code == 200

        resp_perm = client.get(reverse("datasource_permissions_view", kwargs={"code": ds_pub.code}))
        assert resp_perm.status_code == 200

    def test_site_lineage_global_and_concepts_pages(self, client, site_fixtures):
        # Lineage global requires login
        resp_lin_anon = client.get(reverse("lineage_global"))
        assert resp_lin_anon.status_code == 302

        client.force_login(site_fixtures["user"])
        resp_lin = client.get(reverse("lineage_global"))
        assert resp_lin.status_code == 200
        assert "portal/site/catalog/lineage_global.html" in [t.name for t in resp_lin.templates]

        resp_con = client.get(reverse("site_concepts"))
        assert resp_con.status_code == 200
        assert "portal/site/knowledge/concepts.html" in [t.name for t in resp_con.templates]
        assert 'id="siteMobileNav"' in resp_con.content.decode("utf-8")

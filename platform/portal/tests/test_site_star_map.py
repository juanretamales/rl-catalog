import json

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from core.models import (
    Artifact,
    DataSource,
    DataSourceField,
    DataSourceProbeLink,
    DataSourceRelation,
    DataSourceStructure,
    DataSourceType,
    RLProbeNode,
    VisibilityLevel,
)
from core.utils.star_map import build_star_map_graph

User = get_user_model()


class StarMapTests(TestCase):
    """Pruebas unitarias e integración para build_star_map_graph y star_map_view."""

    def setUp(self):
        self.ds_type = DataSourceType.objects.create(
            code="POSTGRES",
            name="PostgreSQL",
            is_active=True,
        )
        self.vl_pub = VisibilityLevel.objects.create(code="PUB", name="Public")
        self.vl_res = VisibilityLevel.objects.create(code="RES", name="Restricted")

        self.user_auth = User.objects.create_user(
            username="star_auth",
            password="password123",
        )
        self.user_staff = User.objects.create_superuser(
            username="star_staff",
            password="password123",
            email="star_staff@example.com",
        )

        # DataSources publicados: 2 visibles (PUB) y 1 restringido (RES)
        self.ds_orders = DataSource.objects.create(
            code="DS-ORDERS",
            name="Orders DB",
            status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_pub,
            created_by=self.user_staff,
            data_source_type=self.ds_type,
        )
        self.ds_analytics = DataSource.objects.create(
            code="DS-ANALYTICS",
            name="Analytics DWH",
            status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_pub,
            created_by=self.user_staff,
            data_source_type=self.ds_type,
        )
        self.ds_unrelated = DataSource.objects.create(
            code="DS-UNRELATED",
            name="Unrelated Catalog",
            status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_pub,
            created_by=self.user_staff,
            data_source_type=self.ds_type,
        )
        self.ds_res = DataSource.objects.create(
            code="DS-SECRET",
            name="Secret HR",
            status=DataSource.Status.PUBLISHED,
            visibility_level=self.vl_res,
            created_by=self.user_staff,
            data_source_type=self.ds_type,
        )

        # Probe + Link hacia ds_orders
        self.probe = RLProbeNode.objects.create(
            code="probe-core-01",
            name="Probe Core 01",
            base_url="http://127.0.0.1:8080",
            probe_id="probe-01",
            key_id="key-01",
            status=RLProbeNode.Status.ACTIVE,
            created_by=self.user_staff,
        )
        self.probe_link = DataSourceProbeLink.objects.create(
            datasource=self.ds_orders,
            probe_node=self.probe,
            probe_target="pg-orders",
            source_path="pg-orders.public",
            source_type="DATABASE",
        )

        # Estructuras dentro de ds_orders (con FK entre ellas)
        self.struct_customers = DataSourceStructure.objects.create(
            datasource=self.ds_orders,
            name="customers",
            kind=DataSourceStructure.Kind.TABLE,
        )
        self.struct_orders = DataSourceStructure.objects.create(
            datasource=self.ds_orders,
            name="orders",
            kind=DataSourceStructure.Kind.TABLE,
        )
        DataSourceField.objects.create(
            structure=self.struct_customers,
            name="id",
            data_type=DataSourceField.DataType.INTEGER,
            is_primary_key=True,
        )
        DataSourceField.objects.create(
            structure=self.struct_orders,
            name="customer_id",
            data_type=DataSourceField.DataType.INTEGER,
            is_foreign_key=True,
            metadata={
                "referenced_table": "customers",
                "referenced_column": "id",
            },
        )

        # Estructura destino en ds_analytics y estructura oculta en ds_res
        self.struct_fact_orders = DataSourceStructure.objects.create(
            datasource=self.ds_analytics,
            name="fact_orders",
            kind=DataSourceStructure.Kind.TABLE,
        )
        self.struct_secret = DataSourceStructure.objects.create(
            datasource=self.ds_res,
            name="salaries",
            kind=DataSourceStructure.Kind.TABLE,
        )

        # Relación explícita estructura -> estructura entre ds_orders y ds_analytics
        self.rel_struct = DataSourceRelation.objects.create(
            from_datasource=self.ds_orders,
            to_datasource=self.ds_analytics,
            from_structure=self.struct_orders,
            to_structure=self.struct_fact_orders,
            relation_type=DataSourceRelation.RelationType.PRODUCES,
            label="Sync Orders",
            created_by=self.user_staff,
        )

        # Artifact (ETL) con input=ds_orders y output=ds_analytics
        self.artifact = Artifact.objects.create(
            name="ETL Orders to Analytics",
            artifact_type=Artifact.ArtifactType.ETL,
            status=Artifact.Status.CREATED,
            owner=self.user_staff,
            created_by=self.user_staff,
        )
        self.artifact.inputs.add(self.ds_orders)
        self.artifact.outputs.add(self.ds_analytics)

        self.star_map_url = reverse("star_map")

    def test_build_star_map_graph_includes_probe_ds_structures_fk_relation_and_artifact(self):
        graph = build_star_map_graph(self.user_auth)
        nodes_by_id = {n["id"]: n for n in graph["nodes"]}
        edges_by_id = {e["id"]: e for e in graph["edges"]}

        # Nodos esperados: Probe, DataSources visibles, Structures visibles y Artifact
        probe_id = f"probe-{self.probe.id}"
        self.assertIn(probe_id, nodes_by_id)
        self.assertEqual(nodes_by_id[probe_id]["data"]["node_kind"], "probe")

        self.assertIn(f"ds-{self.ds_orders.code}", nodes_by_id)
        self.assertIn(f"ds-{self.ds_analytics.code}", nodes_by_id)
        self.assertIn(f"ds-{self.ds_unrelated.code}", nodes_by_id)

        self.assertIn(f"struct-{self.struct_customers.id}", nodes_by_id)
        self.assertIn(f"struct-{self.struct_orders.id}", nodes_by_id)
        self.assertIn(f"struct-{self.struct_fact_orders.id}", nodes_by_id)

        art_id = f"art-{self.artifact.id}"
        self.assertIn(art_id, nodes_by_id)
        self.assertEqual(nodes_by_id[art_id]["data"]["node_kind"], "artifact")

        # Arista probe_link
        probe_edge_id = f"edge-probe-{self.probe.id}-{self.ds_orders.id}"
        self.assertIn(probe_edge_id, edges_by_id)
        self.assertEqual(edges_by_id[probe_edge_id]["source"], probe_id)
        self.assertEqual(
            edges_by_id[probe_edge_id]["target"], f"ds-{self.ds_orders.code}"
        )
        self.assertEqual(
            edges_by_id[probe_edge_id]["data"]["edge_kind"], "probe_link"
        )

        # Arista FK entre struct_orders -> struct_customers
        fk_edges = [
            e for e in graph["edges"] if e["data"].get("edge_kind") == "fk"
        ]
        self.assertEqual(len(fk_edges), 1)
        self.assertEqual(fk_edges[0]["source"], f"struct-{self.struct_orders.id}")
        self.assertEqual(
            fk_edges[0]["target"], f"struct-{self.struct_customers.id}"
        )

        # Arista relation conectando exactamente struct -> struct
        rel_edge_id = f"edge-rel-{self.rel_struct.id}"
        self.assertIn(rel_edge_id, edges_by_id)
        self.assertEqual(
            edges_by_id[rel_edge_id]["source"], f"struct-{self.struct_orders.id}"
        )
        self.assertEqual(
            edges_by_id[rel_edge_id]["target"],
            f"struct-{self.struct_fact_orders.id}",
        )
        self.assertEqual(edges_by_id[rel_edge_id]["data"]["edge_kind"], "relation")

        # Aristas Artifact inputs -> outputs
        art_in_id = f"edge-art-in-{self.artifact.id}-{self.ds_orders.id}"
        art_out_id = f"edge-art-out-{self.artifact.id}-{self.ds_analytics.id}"
        self.assertIn(art_in_id, edges_by_id)
        self.assertEqual(edges_by_id[art_in_id]["source"], f"ds-{self.ds_orders.code}")
        self.assertEqual(edges_by_id[art_in_id]["target"], art_id)
        self.assertEqual(edges_by_id[art_in_id]["data"]["edge_kind"], "artifact_in")

        self.assertIn(art_out_id, edges_by_id)
        self.assertEqual(edges_by_id[art_out_id]["source"], art_id)
        self.assertEqual(
            edges_by_id[art_out_id]["target"], f"ds-{self.ds_analytics.code}"
        )
        self.assertEqual(edges_by_id[art_out_id]["data"]["edge_kind"], "artifact_out")

    def test_build_star_map_graph_respects_visibility_res_hidden_for_non_staff(self):
        graph_auth = build_star_map_graph(self.user_auth)
        auth_node_ids = {n["id"] for n in graph_auth["nodes"]}

        self.assertNotIn(f"ds-{self.ds_res.code}", auth_node_ids)
        self.assertNotIn(f"struct-{self.struct_secret.id}", auth_node_ids)

        graph_staff = build_star_map_graph(self.user_staff)
        staff_node_ids = {n["id"] for n in graph_staff["nodes"]}

        self.assertIn(f"ds-{self.ds_res.code}", staff_node_ids)
        self.assertIn(f"struct-{self.struct_secret.id}", staff_node_ids)

    def test_build_star_map_graph_datasource_code_focuses_on_neighbors(self):
        graph = build_star_map_graph(self.user_auth, datasource_code="DS-ORDERS")
        nodes_by_id = {n["id"]: n for n in graph["nodes"]}

        # Incluye foco y vecino relacionado, excluye DS-UNRELATED
        self.assertIn(f"ds-{self.ds_orders.code}", nodes_by_id)
        self.assertTrue(
            nodes_by_id[f"ds-{self.ds_orders.code}"]["data"]["is_focused"]
        )
        self.assertIn(f"ds-{self.ds_analytics.code}", nodes_by_id)
        self.assertFalse(
            nodes_by_id[f"ds-{self.ds_analytics.code}"]["data"]["is_focused"]
        )
        self.assertNotIn(f"ds-{self.ds_unrelated.code}", nodes_by_id)

        # Si el código no existe o está restringido para el usuario, retorna grafo vacío
        empty_graph = build_star_map_graph(
            self.user_auth, datasource_code="DS-SECRET"
        )
        self.assertEqual(empty_graph, {"nodes": [], "edges": []})

    def test_star_map_view_requires_authentication(self):
        self.client.logout()
        response = self.client.get(self.star_map_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_star_map_view_authenticated_and_datasource_filter(self):
        self.client.login(username="star_auth", password="password123")

        response = self.client.get(self.star_map_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "portal/site/catalog/star_map.html")
        self.assertTemplateUsed(response, "portal/base.html")

        ds_codes = [ds.code for ds in response.context["datasources"]]
        self.assertIn(self.ds_orders.code, ds_codes)
        self.assertNotIn(self.ds_res.code, ds_codes)
        self.assertEqual(response.context["selected_datasource_code"], "")

        payload = json.loads(response.context["star_map_json"])
        self.assertTrue(len(payload["nodes"]) > 0)

        # Filtro ?datasource=DS-ORDERS
        filtered_response = self.client.get(
            self.star_map_url, {"datasource": self.ds_orders.code}
        )
        self.assertEqual(filtered_response.status_code, 200)
        self.assertEqual(
            filtered_response.context["selected_datasource_code"],
            self.ds_orders.code,
        )
        filtered_payload = json.loads(filtered_response.context["star_map_json"])
        filtered_node_ids = {n["id"] for n in filtered_payload["nodes"]}
        self.assertIn(f"ds-{self.ds_orders.code}", filtered_node_ids)
        self.assertIn(f"ds-{self.ds_analytics.code}", filtered_node_ids)
        self.assertNotIn(f"ds-{self.ds_unrelated.code}", filtered_node_ids)

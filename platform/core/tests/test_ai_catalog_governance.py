from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase

from core.datasource_handlers import DataSourceHandlerRegistry, MetadataValidationError
from core.datasource_handlers.types.ai import (
    AIDataSourceHandler,
    AIModelDataSourceHandler,
    AIVolumeDataSourceHandler,
    FeatureStoreDataSourceHandler,
    MCPServerDataSourceHandler,
    VectorStoreDataSourceHandler,
)
from core.models import (
    Artifact,
    Classification,
    ClassificationOption,
    DataSource,
    DataSourceStructure,
    DataSourceType,
    RLProbeNode,
    GovernanceRole,
    VisibilityLevel,
)
from core.services.ai_governance_seed import MODEL_CARD_TEMPLATE_MD, seed_ai_governance
from core.services.datasource.probe_import import ImportProbeCatalogService
from core.utils.star_map import build_star_map_graph

User = get_user_model()


class AICatalogGovernanceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="ai_steward",
            email="ai_steward@example.com",
            password="pass",
            is_staff=True,
        )
        self.visibility, _ = VisibilityLevel.objects.get_or_create(
            code="PUBLIC",
            defaults={"name": "Público"},
        )

    def test_seed_ai_governance_is_idempotent(self):
        first = seed_ai_governance()
        self.assertEqual(first["datasource_types_created"], 6)
        self.assertEqual(first["classifications_created"], 3)
        self.assertEqual(first["classification_options_created"], 15)
        self.assertEqual(first["governance_roles_created"], 3)

        second = seed_ai_governance()
        self.assertEqual(second["datasource_types_created"], 0)
        self.assertEqual(second["classifications_created"], 0)
        self.assertEqual(second["classification_options_created"], 0)
        self.assertEqual(second["governance_roles_created"], 0)

        out = StringIO()
        call_command("seed_ai_governance", stdout=out)
        self.assertIn("Seed AI Governance completado", out.getvalue())

        ai_parent = DataSourceType.objects.get(code="ai")
        self.assertEqual(ai_parent.name, "Inteligencia Artificial")
        child_codes = set(
            DataSourceType.objects.filter(parent=ai_parent).values_list("code", flat=True)
        )
        self.assertEqual(
            child_codes,
            {"ai_model", "ai_volume", "vector_store", "feature_store", "mcp_server"},
        )

        self.assertEqual(
            Classification.objects.filter(
                code__in=["AI_DEPLOYMENT_MODE", "AI_PROVIDER", "EU_AI_ACT_RISK"]
            ).count(),
            3,
        )
        self.assertEqual(
            ClassificationOption.objects.filter(
                classification__code="AI_DEPLOYMENT_MODE"
            ).count(),
            3,
        )
        self.assertEqual(
            ClassificationOption.objects.filter(classification__code="AI_PROVIDER").count(),
            8,
        )
        self.assertEqual(
            ClassificationOption.objects.filter(
                classification__code="EU_AI_ACT_RISK"
            ).count(),
            4,
        )
        self.assertEqual(
            GovernanceRole.objects.filter(
                code__in=["AI_OWNER", "MODEL_STEWARD", "HUMAN_OVERSIGHT"]
            ).count(),
            3,
        )
        self.assertIn("Model Card / Dataset Sheet", MODEL_CARD_TEMPLATE_MD)
        self.assertIn("Art. 14", MODEL_CARD_TEMPLATE_MD)

    def test_ai_handlers_registered_and_strict_schema(self):
        expected = {
            "ai_model": AIModelDataSourceHandler,
            "ai_volume": AIVolumeDataSourceHandler,
            "vector_store": VectorStoreDataSourceHandler,
            "feature_store": FeatureStoreDataSourceHandler,
            "mcp_server": MCPServerDataSourceHandler,
        }
        for code, cls in expected.items():
            handler = DataSourceHandlerRegistry.get_handler(code)
            self.assertIsInstance(handler, cls)
            self.assertIsInstance(handler, AIDataSourceHandler)
            schema = handler.get_metadata_schema()
            self.assertFalse(schema.get("additionalProperties", True))
            defaults = handler.get_default_metadata()
            self.assertEqual(defaults.get("metadata_version"), 1)
            validated = handler.validate_metadata(defaults)
            self.assertEqual(validated["metadata_version"], 1)

            with self.assertRaises(MetadataValidationError):
                handler.validate_metadata({"metadata_version": 1, "secret_url": "http://bad"})

    def test_artifact_types_and_structure_kinds(self):
        for expected_type in ("ML_TRAINING", "RAG_PIPELINE", "AI_AGENT", "INFERENCE"):
            self.assertIn(expected_type, Artifact.ArtifactType.values)

        for expected_kind in ("MODEL_VERSION", "TOOL", "COLLECTION"):
            self.assertIn(expected_kind, DataSourceStructure.Kind.values)

    def test_probe_import_ollama_mcp_mlflow_payloads(self):
        seed_ai_governance()
        node = RLProbeNode.objects.create(
            code="probe-ai-01",
            name="AI Probe",
            base_url="http://localhost:8090",
            probe_id="probe-ai-01",
            key_id="key-ai-01",
            status=RLProbeNode.Status.ACTIVE,
        )

        # 1. Ollama payload -> MODEL_VERSION
        ollama_catalog = {
            "ollama-local": {
                "schemas": {
                    "models": {
                        "tables": {
                            "llama3:8b": {
                                "type": "MODEL_VERSION",
                                "description": "Llama 3 8B local model",
                                "fields": [
                                    {"name": "context_length", "type": "INTEGER", "nullable": False},
                                ],
                            }
                        }
                    }
                }
            }
        }
        res_ollama = ImportProbeCatalogService().import_catalog(
            node=node,
            target_name="ollama-local",
            catalog=ollama_catalog,
            user=self.user,
            connector="ollama",
        )
        self.assertGreaterEqual(res_ollama["datasources_created"], 2)
        self.assertEqual(res_ollama["structures_synced"], 1)
        llama_ds = DataSource.objects.get(name="llama3:8b")
        self.assertEqual(llama_ds.data_source_type.code, "ai_model")
        self.assertTrue(
            DataSourceStructure.objects.filter(
                datasource=llama_ds, kind=DataSourceStructure.Kind.MODEL_VERSION
            ).exists()
        )

        # 2. MCP payload -> TOOL
        mcp_catalog = {
            "github-mcp": {
                "schemas": {
                    "tools": {
                        "tables": {
                            "search_issues": {
                                "type": "TOOL",
                                "description": "Search GitHub issues",
                                "fields": [
                                    {"name": "query", "type": "STRING", "nullable": False},
                                ],
                            }
                        }
                    }
                }
            }
        }
        res_mcp = ImportProbeCatalogService().import_catalog(
            node=node,
            target_name="github-mcp",
            catalog=mcp_catalog,
            user=self.user,
            connector="mcp",
        )
        self.assertEqual(res_mcp["structures_synced"], 1)
        tool_ds = DataSource.objects.get(name="search_issues")
        self.assertEqual(tool_ds.data_source_type.code, "mcp_server")
        self.assertTrue(
            DataSourceStructure.objects.filter(
                datasource=tool_ds, kind=DataSourceStructure.Kind.TOOL
            ).exists()
        )

        # 3. MLflow payload -> MODEL_VERSION + COLLECTION
        mlflow_catalog = {
            "mlflow-registry": {
                "schemas": {
                    "registered": {
                        "tables": {
                            "churn-xgb-v2": {
                                "type": "MODEL_VERSION",
                                "description": "Churn XGBoost champion",
                                "fields": [],
                            },
                            "eval-embeddings": {
                                "type": "COLLECTION",
                                "description": "Embedding collection",
                                "fields": [],
                            },
                        }
                    }
                }
            }
        }
        res_mlflow = ImportProbeCatalogService().import_catalog(
            node=node,
            target_name="mlflow-registry",
            catalog=mlflow_catalog,
            user=self.user,
            connector="mlflow",
        )
        self.assertEqual(res_mlflow["structures_synced"], 2)
        self.assertEqual(
            DataSource.objects.get(name="eval-embeddings").data_source_type.code,
            "vector_store",
        )

    def test_star_map_ai_nodes_have_layer_and_icon_metadata(self):
        seed_ai_governance()
        ai_model_type = DataSourceType.objects.get(code="ai_model")
        mcp_type = DataSourceType.objects.get(code="mcp_server")

        ds_model = DataSource.objects.create(
            code="DS-LLM-1",
            name="LLM Corporativo",
            description="Modelo base",
            data_source_type=ai_model_type,
            visibility_level=self.visibility,
            status=DataSource.Status.PUBLISHED,
            created_by=self.user,
        )
        ds_mcp = DataSource.objects.create(
            code="DS-MCP-1",
            name="MCP Tools",
            description="Servidor MCP",
            data_source_type=mcp_type,
            visibility_level=self.visibility,
            status=DataSource.Status.PUBLISHED,
            created_by=self.user,
        )
        DataSourceStructure.objects.create(
            datasource=ds_mcp,
            kind=DataSourceStructure.Kind.TOOL,
            name="query_catalog",
        )

        agent = Artifact.objects.create(
            name="Agente Soporte",
            description="Agente RAG",
            owner=self.user,
            created_by=self.user,
            artifact_type=Artifact.ArtifactType.AI_AGENT,
        )
        agent.inputs.add(ds_model, ds_mcp)

        graph = build_star_map_graph(self.user)
        nodes_by_id = {n["id"]: n for n in graph["nodes"]}

        model_node = nodes_by_id["ds-DS-LLM-1"]["data"]
        self.assertEqual(model_node["layer"], "ai")
        self.assertTrue(model_node["is_ai"])
        self.assertEqual(model_node["icon"], "bi-cpu")
        self.assertEqual(model_node["type_code"], "ai_model")

        agent_node = nodes_by_id[f"art-{agent.id}"]["data"]
        self.assertEqual(agent_node["layer"], "ai")
        self.assertTrue(agent_node["is_ai"])
        self.assertEqual(agent_node["icon"], "bi-robot")
        self.assertEqual(agent_node["artifact_type_code"], "AI_AGENT")

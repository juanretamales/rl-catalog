from django.test import TestCase
from django.contrib.auth import get_user_model
from core.models import (
    DataSource,
    DataSourceProbeLink,
    DataSourceStructure,
    DataSourceField,
    DataSourceRelation,
    RLProbeNode,
    DataSourceType,
)
from core.services.datasource.probe_import import ImportProbeCatalogService

User = get_user_model()


class ProbeImportServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="test_importer")
        self.node = RLProbeNode.objects.create(
            code="test-node",
            name="Test Node",
            base_url="http://127.0.0.1:8080",
            probe_id="probe-test-1",
            key_id="key-1",
            status=RLProbeNode.Status.ACTIVE,
        )

        # Mock catalog payload returned by RL Probe
        self.mock_catalog = {
            "sakila": {
                "schemas": {
                    "public": {
                        "tables": {
                            "actor": {
                                "type": "TABLE",
                                "description": "Table storing actor details",
                                "fields": [
                                    {
                                        "name": "actor_id",
                                        "type": "smallint unsigned",
                                        "is_pk": True,
                                        "is_fk": False,
                                        "description": "Primary key for actor",
                                    },
                                    {
                                        "name": "first_name",
                                        "type": "varchar(45)",
                                        "is_pk": False,
                                        "is_fk": False,
                                        "description": "Actor first name",
                                    },
                                ],
                            },
                            "film_actor": {
                                "type": "TABLE",
                                "description": "Mapping of actors to films",
                                "fields": [
                                    {
                                        "name": "actor_id",
                                        "type": "smallint unsigned",
                                        "is_pk": True,
                                        "is_fk": True,
                                        "referenced_table": "actor",
                                        "referenced_column": "actor_id",
                                        "description": "FK pointing to actor",
                                    },
                                    {
                                        "name": "film_id",
                                        "type": "smallint unsigned",
                                        "is_pk": True,
                                        "is_fk": False,
                                        "description": "Film identifier",
                                    },
                                ],
                            },
                        }
                    }
                }
            }
        }

    def test_import_catalog_with_lineage(self):
        """Test importing full catalog with FK automated lineage and metadata comments."""
        service = ImportProbeCatalogService()
        stats = service.import_catalog(
            node=self.node,
            target_name="mysql-sakila",
            catalog=self.mock_catalog,
            user=self.user,
            import_lineage=True,
        )

        self.assertEqual(stats["datasources_created"], 3)  # sakila (db), actor, film_actor
        self.assertEqual(stats["fields_synced"], 4)
        self.assertEqual(stats["lineage_relations_created"], 3)  # 2 jerárquicos (actor y film_actor a db) + 1 FK (film_actor -> actor)

        # Verify probe links
        actor_link = DataSourceProbeLink.objects.get(source_path="mysql-sakila.sakila.public.actor")
        self.assertEqual(actor_link.sync_status, DataSourceProbeLink.SyncStatus.ACTIVE)
        self.assertEqual(actor_link.source_type, "TABLE")
        self.assertEqual(actor_link.probe_node, self.node)

        # Verify fields and comments/help
        actor_ds = actor_link.datasource
        self.assertEqual(actor_ds.description, "Table storing actor details")

        struct = DataSourceStructure.objects.get(datasource=actor_ds)
        field_actor_id = DataSourceField.objects.get(structure=struct, name="actor_id")
        self.assertTrue(field_actor_id.is_primary_key)
        # Pilar 6: DDL comments go into source_description; human description stays untouched.
        self.assertEqual(field_actor_id.source_description, "Primary key for actor")
        self.assertEqual(field_actor_id.description, "")

        # Verify lineage relation between film_actor and actor
        film_actor_link = DataSourceProbeLink.objects.get(source_path="mysql-sakila.sakila.public.film_actor")
        film_actor_ds = film_actor_link.datasource
        relation = DataSourceRelation.objects.get(
            from_datasource=film_actor_ds,
            to_datasource=actor_ds,
        )
        self.assertEqual(relation.relation_type, DataSourceRelation.RelationType.DEPENDS_ON)
        self.assertEqual(relation.lineage_confidence, DataSourceRelation.LineageConfidence.AUTOMATED)

    def test_import_catalog_without_lineage(self):
        """When import_lineage=False, FK lineage relations are not created."""
        service = ImportProbeCatalogService()
        stats = service.import_catalog(
            node=self.node,
            target_name="mysql-sakila",
            catalog=self.mock_catalog,
            user=self.user,
            import_lineage=False,
        )

        self.assertEqual(stats["datasources_created"], 3)
        self.assertEqual(stats["lineage_relations_created"], 0)
        self.assertEqual(DataSourceRelation.objects.filter(lineage_confidence=DataSourceRelation.LineageConfidence.AUTOMATED).count(), 0)

    def test_orphaned_detection_on_second_sync(self):
        """When a table is removed in target, subsequent sync marks it as ORPHANED_IN_SOURCE."""
        service = ImportProbeCatalogService()
        # First sync with 2 tables
        service.import_catalog(
            node=self.node,
            target_name="mysql-sakila",
            catalog=self.mock_catalog,
            user=self.user,
            import_lineage=True,
        )

        # Second sync with actor table removed
        smaller_catalog = {
            "sakila": {
                "schemas": {
                    "public": {
                        "tables": {
                            "film_actor": self.mock_catalog["sakila"]["schemas"]["public"]["tables"]["film_actor"]
                        }
                    }
                }
            }
        }

        stats = service.import_catalog(
            node=self.node,
            target_name="mysql-sakila",
            catalog=smaller_catalog,
            user=self.user,
            import_lineage=True,
        )

        self.assertGreaterEqual(stats["orphaned_detected"], 1)
        actor_link = DataSourceProbeLink.objects.get(source_path="mysql-sakila.sakila.public.actor")
        self.assertEqual(actor_link.sync_status, DataSourceProbeLink.SyncStatus.ORPHANED_IN_SOURCE)

    def test_import_openapi_catalog_with_endpoints_and_api_types(self):
        """Importing an OpenAPI catalog maps ENDPOINT/RESOURCE kinds and uses API DataSourceTypes without DB fallback."""
        # Seed DB/POSTGRES types to verify openapi does not fall back to them
        DataSourceType.objects.get_or_create(code="POSTGRES", defaults={"name": "PostgreSQL"})
        DataSourceType.objects.get_or_create(code="DB", defaults={"name": "Database"})

        openapi_catalog = {
            "petstore": {
                "schemas": {
                    "public": {
                        "tables": {
                            "GET /pets": {
                                "type": "ENDPOINT",
                                "description": "List all pets",
                                "fields": [
                                    {
                                        "name": "limit",
                                        "type": "integer",
                                        "is_pk": False,
                                        "is_fk": False,
                                        "description": "How many items to return",
                                    },
                                    {
                                        "name": "id",
                                        "type": "string",
                                        "is_pk": True,
                                        "is_fk": False,
                                        "description": "Pet identifier",
                                    },
                                ],
                            },
                            "Pet": {
                                "type": "RESOURCE",
                                "description": "Pet resource schema",
                                "fields": [
                                    {
                                        "name": "name",
                                        "type": "string",
                                        "is_pk": False,
                                        "is_fk": False,
                                        "description": "Pet name",
                                    }
                                ],
                            },
                        }
                    }
                }
            }
        }

        service = ImportProbeCatalogService()
        stats = service.import_catalog(
            node=self.node,
            target_name="petstore-api",
            catalog=openapi_catalog,
            user=self.user,
            connector="openapi",
            import_lineage=True,
        )

        self.assertEqual(stats["datasources_created"], 3)  # petstore (api root), GET /pets, Pet
        self.assertEqual(stats["structures_synced"], 2)
        self.assertEqual(stats["fields_synced"], 3)

        root_link = DataSourceProbeLink.objects.get(source_path="petstore-api.petstore")
        self.assertEqual(root_link.datasource.data_source_type.code, "openapi_api")
        self.assertNotIn(root_link.datasource.data_source_type.code, {"DB", "POSTGRES"})

        endpoint_link = DataSourceProbeLink.objects.get(source_path="petstore-api.petstore.public.GET /pets")
        self.assertEqual(endpoint_link.source_type, "ENDPOINT")
        self.assertEqual(endpoint_link.datasource.data_source_type.code, "openapi_endpoint")

        endpoint_struct = DataSourceStructure.objects.get(datasource=endpoint_link.datasource)
        self.assertEqual(endpoint_struct.kind, DataSourceStructure.Kind.ENDPOINT)

        limit_field = DataSourceField.objects.get(structure=endpoint_struct, name="limit")
        self.assertEqual(limit_field.data_type, DataSourceField.DataType.INTEGER)
        self.assertEqual(limit_field.source_description, "How many items to return")

        resource_link = DataSourceProbeLink.objects.get(source_path="petstore-api.petstore.public.Pet")
        self.assertEqual(resource_link.source_type, "RESOURCE")
        self.assertEqual(resource_link.datasource.data_source_type.code, "openapi_resource")
        resource_struct = DataSourceStructure.objects.get(datasource=resource_link.datasource)
        self.assertEqual(resource_struct.kind, DataSourceStructure.Kind.RESOURCE)

    def test_sync_catalog_maps_endpoint_and_resource_kinds(self):
        """SyncDataSourceMetadataService maps ENDPOINT and RESOURCE table_type values."""
        from core.services.datasource.sync import SyncDataSourceMetadataService

        api_type = DataSourceType.objects.create(code="rest_service", name="REST Service")
        api_ds = DataSource.objects.create(
            code="DS-PETSTORE",
            name="Petstore API",
            data_source_type=api_type,
            status=DataSource.Status.PUBLISHED,
            created_by=self.user,
        )

        sync_service = SyncDataSourceMetadataService(datasource=api_ds, user=self.user)
        stats = sync_service.sync_catalog(
            {
                "petstore": {
                    "schemas": {
                        "v1": {
                            "tables": {
                                "GET /pets": {
                                    "type": "ENDPOINT",
                                    "description": "List pets",
                                    "fields": [{"name": "limit", "type": "integer"}],
                                },
                                "Pet": {
                                    "type": "RESOURCE",
                                    "description": "Pet model",
                                    "fields": [{"name": "name", "type": "varchar"}],
                                },
                            }
                        }
                    }
                }
            }
        )

        self.assertEqual(stats["schemas_created"], 1)
        self.assertEqual(stats["tables_created"], 2)
        self.assertEqual(stats["fields_created"], 2)

        endpoint_struct = DataSourceStructure.objects.get(datasource=api_ds, name="GET /pets")
        self.assertEqual(endpoint_struct.kind, DataSourceStructure.Kind.ENDPOINT)

        resource_struct = DataSourceStructure.objects.get(datasource=api_ds, name="Pet")
        self.assertEqual(resource_struct.kind, DataSourceStructure.Kind.RESOURCE)

    def test_non_db_connectors_do_not_fallback_to_db(self):
        """Streaming, pipeline, observability and storage connectors resolve to their own family even if DB exists."""
        DataSourceType.objects.get_or_create(code="DB", defaults={"name": "Database"})
        DataSourceType.objects.get_or_create(code="POSTGRES", defaults={"name": "PostgreSQL"})

        for conn, expected_code, expected_parent in (
            ("kafka", "kafka", "streaming"),
            ("airflow", "airflow", "pipeline"),
            ("grafana", "grafana", "observability"),
            ("s3", "s3", "storage"),
        ):
            svc = ImportProbeCatalogService(connector=conn)
            ds_type = svc._resolve_ds_type("database")
            self.assertEqual(ds_type.code, expected_code)
            self.assertIsNotNone(ds_type.parent)
            self.assertEqual(ds_type.parent.code, expected_parent)

    def test_vector_and_ai_connectors_and_structure_kinds(self):
        """qdrant maps to vector_store, sagemaker to ai_model, and TOPIC/BUCKET/DAG map to RESOURCE."""
        qdrant_type = ImportProbeCatalogService(connector="qdrant")._resolve_ds_type("collection")
        self.assertEqual(qdrant_type.code, "vector_store")

        sm_type = ImportProbeCatalogService(connector="sagemaker")._resolve_ds_type("model_version")
        self.assertEqual(sm_type.code, "ai_model")

        for raw_kind in ("TOPIC", "BUCKET", "DAG", "DASHBOARD", "METRIC", "SOBJECT"):
            _, kind, _ = ImportProbeCatalogService._resolve_table_kind(raw_kind)
            self.assertEqual(kind, DataSourceStructure.Kind.RESOURCE)

    def test_seed_connector_types_is_idempotent(self):
        """seed_connector_types creates all categories/subtypes and is safe to run twice."""
        from core.services.connector_types_seed import seed_connector_types

        first = seed_connector_types()
        self.assertGreater(first["total_subtypes"], 60)
        second = seed_connector_types()
        self.assertEqual(second["roots_created"], 0)
        self.assertEqual(second["subtypes_created"], 0)

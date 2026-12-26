import pytest
from django.contrib.auth import get_user_model

from core.models import (
    DataSource,
    DataSourceField,
    DataSourceProbeLink,
    DataSourceRelation,
    DataSourceStructure,
    DataSourceType,
    RLProbeNode,
    VisibilityLevel,
)
from core.services.datasource import (
    ImportProbeCatalogService,
    SyncDataSourceMetadataService,
    UpdateDataSourceFieldService,
    UpdateDataSourceStructureService,
)
from core.utils.datasource_structure_links import resolve_structure_datasources
from core.utils.diagram import build_datasource_diagram

User = get_user_model()


@pytest.fixture
def ds_owner(db):
    return User.objects.create_user(username="ds_owner", password="Password123!")


@pytest.fixture
def regular_user(db):
    return User.objects.create_user(username="regular_viewer", password="Password123!")


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="staff_viewer",
        password="Password123!",
        is_staff=True,
        is_superuser=True,
    )


@pytest.fixture
def db_type(db):
    ds_type, _ = DataSourceType.objects.get_or_create(
        code="POSTGRES",
        defaults={"name": "PostgreSQL"},
    )
    return ds_type


@pytest.fixture
def pub_visibility(db):
    vl, _ = VisibilityLevel.objects.get_or_create(
        code="PUB",
        defaults={"name": "Público"},
    )
    return vl


@pytest.fixture
def res_visibility(db):
    vl, _ = VisibilityLevel.objects.get_or_create(
        code="RES",
        defaults={"name": "Restringido"},
    )
    return vl


@pytest.mark.django_db
class TestStructureAndFieldCuratedUpdateServices:
    def test_update_structure_updates_curated_fields_and_preserves_source_description(
        self, ds_owner, db_type
    ):
        ds = DataSource.objects.create(
            code="DS-STRUCT-UPD",
            name="DS Struct",
            data_source_type=db_type,
            created_by=ds_owner,
        )
        structure = DataSourceStructure.objects.create(
            datasource=ds,
            kind=DataSourceStructure.Kind.TABLE,
            name="orders",
            display_name="orders",
            source_description="DDL comment: raw orders table",
            description="",
            created_by=ds_owner,
        )

        updated = UpdateDataSourceStructureService.execute(
            structure,
            {
                "display_name": "Órdenes de Compra",
                "description": "Tabla curada de órdenes comerciales.",
                "source_description": "ATTEMPT_OVERWRITE",
            },
            user=ds_owner,
        )

        updated.refresh_from_db()
        assert updated.display_name == "Órdenes de Compra"
        assert updated.description == "Tabla curada de órdenes comerciales."
        assert updated.source_description == "DDL comment: raw orders table"
        assert updated.updated_by == ds_owner

    def test_update_field_updates_curated_fields_and_preserves_source_description(
        self, ds_owner, db_type
    ):
        ds = DataSource.objects.create(
            code="DS-FIELD-UPD",
            name="DS Field",
            data_source_type=db_type,
            created_by=ds_owner,
        )
        structure = DataSourceStructure.objects.create(
            datasource=ds,
            kind=DataSourceStructure.Kind.TABLE,
            name="orders",
            display_name="orders",
            created_by=ds_owner,
        )
        field = DataSourceField.objects.create(
            structure=structure,
            name="total_amount",
            display_name="total_amount",
            data_type=DataSourceField.DataType.FLOAT,
            source_description="DDL comment: gross amount in CLP",
            description="",
            created_by=ds_owner,
        )

        updated = UpdateDataSourceFieldService.execute(
            field,
            {
                "display_name": "Monto Total",
                "description": "Monto total con IVA incluido.",
                "source_description": "ATTEMPT_OVERWRITE",
            },
            user=ds_owner,
        )

        updated.refresh_from_db()
        assert updated.display_name == "Monto Total"
        assert updated.description == "Monto total con IVA incluido."
        assert updated.source_description == "DDL comment: gross amount in CLP"
        assert updated.updated_by == ds_owner


@pytest.mark.django_db
class TestSyncAndImportPreserveCuratedDescription:
    def test_sync_catalog_writes_source_description_without_overwriting_curated_description(
        self, ds_owner, db_type
    ):
        ds = DataSource.objects.create(
            code="DS-SYNC-META",
            name="DS Sync",
            data_source_type=db_type,
            created_by=ds_owner,
        )
        catalog_v1 = {
            "core_db": {
                "schemas": {
                    "public": {
                        "description": "DDL schema comment v1",
                        "tables": {
                            "customers": {
                                "type": "TABLE",
                                "description": "DDL table comment v1",
                                "fields": [
                                    {
                                        "name": "customer_id",
                                        "type": "integer",
                                        "is_pk": True,
                                        "description": "DDL field comment v1",
                                    }
                                ],
                            }
                        },
                    }
                }
            }
        }

        service = SyncDataSourceMetadataService(ds, user=ds_owner)
        stats1 = service.sync_catalog(catalog_v1)
        assert stats1["schemas_created"] == 1
        assert stats1["tables_created"] == 1
        assert stats1["fields_created"] == 1

        schema_obj = DataSourceStructure.objects.get(datasource=ds, name="public")
        table_obj = DataSourceStructure.objects.get(datasource=ds, name="customers")
        field_obj = DataSourceField.objects.get(structure=table_obj, name="customer_id")

        assert schema_obj.source_description == "DDL schema comment v1"
        assert schema_obj.description == ""
        assert table_obj.source_description == "DDL table comment v1"
        assert table_obj.description == ""
        assert field_obj.source_description == "DDL field comment v1"
        assert field_obj.description == ""

        # Curar descripciones manualmente
        UpdateDataSourceStructureService.execute(
            schema_obj, {"display_name": "Público", "description": "Curated schema desc"}, user=ds_owner
        )
        UpdateDataSourceStructureService.execute(
            table_obj, {"display_name": "Clientes", "description": "Curated table desc"}, user=ds_owner
        )
        UpdateDataSourceFieldService.execute(
            field_obj, {"display_name": "ID Cliente", "description": "Curated field desc"}, user=ds_owner
        )

        # Re-sincronizar con comentarios DDL actualizados
        catalog_v2 = {
            "core_db": {
                "schemas": {
                    "public": {
                        "description": "DDL schema comment v2",
                        "tables": {
                            "customers": {
                                "type": "TABLE",
                                "description": "DDL table comment v2",
                                "fields": [
                                    {
                                        "name": "customer_id",
                                        "type": "integer",
                                        "is_pk": True,
                                        "description": "DDL field comment v2",
                                    }
                                ],
                            }
                        },
                    }
                }
            }
        }
        stats2 = service.sync_catalog(catalog_v2)
        assert stats2["schemas_updated"] == 1
        assert stats2["tables_updated"] == 1
        assert stats2["fields_updated"] == 1

        schema_obj.refresh_from_db()
        table_obj.refresh_from_db()
        field_obj.refresh_from_db()

        assert schema_obj.source_description == "DDL schema comment v2"
        assert schema_obj.description == "Curated schema desc"
        assert table_obj.source_description == "DDL table comment v2"
        assert table_obj.description == "Curated table desc"
        assert field_obj.source_description == "DDL field comment v2"
        assert field_obj.description == "Curated field desc"

    def test_import_probe_catalog_writes_source_description_without_overwriting_curated_description(
        self, ds_owner
    ):
        node = RLProbeNode.objects.create(
            code="probe-sync-node",
            name="Probe Sync Node",
            base_url="http://127.0.0.1:8080",
            probe_id="probe-sync-1",
            key_id="key-sync-1",
            status=RLProbeNode.Status.ACTIVE,
        )
        catalog_v1 = {
            "sales": {
                "schemas": {
                    "public": {
                        "tables": {
                            "invoices": {
                                "type": "TABLE",
                                "description": "DDL invoices v1",
                                "fields": [
                                    {
                                        "name": "invoice_id",
                                        "type": "bigint",
                                        "is_pk": True,
                                        "description": "DDL invoice_id v1",
                                    }
                                ],
                            }
                        }
                    }
                }
            }
        }

        importer = ImportProbeCatalogService()
        importer.import_catalog(
            node=node,
            target_name="pg-sales",
            catalog=catalog_v1,
            user=ds_owner,
            import_lineage=True,
        )

        invoice_link = DataSourceProbeLink.objects.get(
            source_path="pg-sales.sales.public.invoices"
        )
        table_struct = DataSourceStructure.objects.get(
            datasource=invoice_link.datasource, name="invoices"
        )
        field_obj = DataSourceField.objects.get(structure=table_struct, name="invoice_id")

        assert table_struct.source_description == "DDL invoices v1"
        assert table_struct.description == ""
        assert field_obj.source_description == "DDL invoice_id v1"
        assert field_obj.description == ""

        # Curar descripciones de negocio
        UpdateDataSourceStructureService.execute(
            table_struct,
            {"display_name": "Facturas", "description": "Curated invoices business desc"},
            user=ds_owner,
        )
        UpdateDataSourceFieldService.execute(
            field_obj,
            {"display_name": "ID Factura", "description": "Curated invoice_id business desc"},
            user=ds_owner,
        )

        # Re-importar catálogo con comentarios DDL modificados
        catalog_v2 = {
            "sales": {
                "schemas": {
                    "public": {
                        "tables": {
                            "invoices": {
                                "type": "TABLE",
                                "description": "DDL invoices v2",
                                "fields": [
                                    {
                                        "name": "invoice_id",
                                        "type": "bigint",
                                        "is_pk": True,
                                        "description": "DDL invoice_id v2",
                                    }
                                ],
                            }
                        }
                    }
                }
            }
        }
        importer.import_catalog(
            node=node,
            target_name="pg-sales",
            catalog=catalog_v2,
            user=ds_owner,
            import_lineage=True,
        )

        table_struct.refresh_from_db()
        field_obj.refresh_from_db()

        assert table_struct.source_description == "DDL invoices v2"
        assert table_struct.description == "Curated invoices business desc"
        assert field_obj.source_description == "DDL invoice_id v2"
        assert field_obj.description == "Curated invoice_id business desc"


@pytest.mark.django_db
class TestResolveStructureDatasources:
    def test_returns_empty_dict_when_no_structures(self, ds_owner, db_type, regular_user):
        parent_ds = DataSource.objects.create(
            code="DS-EMPTY-STRUCT",
            name="Empty",
            data_source_type=db_type,
            created_by=ds_owner,
        )
        assert resolve_structure_datasources(parent_ds, [], regular_user) == {}

    def test_resolves_children_via_probe_link_and_enforces_visibility(
        self, ds_owner, regular_user, staff_user, db_type, pub_visibility, res_visibility
    ):
        node = RLProbeNode.objects.create(
            code="probe-links-node",
            name="Probe Links Node",
            base_url="http://127.0.0.1:8081",
            probe_id="probe-links-1",
            key_id="key-links-1",
            status=RLProbeNode.Status.ACTIVE,
        )
        parent_ds = DataSource.objects.create(
            code="DS-PARENT-DB",
            name="Parent DB",
            data_source_type=db_type,
            visibility_level=pub_visibility,
            created_by=ds_owner,
        )
        pub_child_ds = DataSource.objects.create(
            code="DS-CHILD-ORDERS",
            name="orders",
            data_source_type=db_type,
            visibility_level=pub_visibility,
            created_by=ds_owner,
        )
        res_child_ds = DataSource.objects.create(
            code="DS-CHILD-PAYROLL",
            name="payroll",
            data_source_type=db_type,
            visibility_level=res_visibility,
            created_by=ds_owner,
        )

        DataSourceProbeLink.objects.create(
            datasource=parent_ds,
            probe_node=node,
            probe_target="pg-main",
            source_path="pg-main.erp",
            source_type="DATABASE",
        )
        DataSourceProbeLink.objects.create(
            datasource=pub_child_ds,
            probe_node=node,
            probe_target="pg-main",
            source_path="pg-main.erp.public.orders",
            source_type="TABLE",
        )
        DataSourceProbeLink.objects.create(
            datasource=res_child_ds,
            probe_node=node,
            probe_target="pg-main",
            source_path="pg-main.erp.public.payroll",
            source_type="TABLE",
        )

        schema_struct = DataSourceStructure.objects.create(
            datasource=parent_ds,
            kind=DataSourceStructure.Kind.SCHEMA,
            name="public",
        )
        orders_struct = DataSourceStructure.objects.create(
            datasource=parent_ds,
            parent=schema_struct,
            kind=DataSourceStructure.Kind.TABLE,
            name="orders",
        )
        payroll_struct = DataSourceStructure.objects.create(
            datasource=parent_ds,
            parent=schema_struct,
            kind=DataSourceStructure.Kind.TABLE,
            name="payroll",
        )

        roots = list(
            parent_ds.structures.filter(parent__isnull=True).prefetch_related("children")
        )

        # Regular user only sees PUB child, RES child is filtered out
        resolved_regular = resolve_structure_datasources(parent_ds, roots, regular_user)
        assert resolved_regular == {orders_struct.id: pub_child_ds}

        # Staff user sees both PUB and RES children
        resolved_staff = resolve_structure_datasources(parent_ds, roots, staff_user)
        assert resolved_staff[orders_struct.id] == pub_child_ds
        assert resolved_staff[payroll_struct.id] == res_child_ds

    def test_resolves_children_via_depends_on_relation_fallback(
        self, ds_owner, regular_user, db_type, pub_visibility
    ):
        parent_ds = DataSource.objects.create(
            code="DS-REL-PARENT",
            name="Rel Parent",
            data_source_type=db_type,
            visibility_level=pub_visibility,
            created_by=ds_owner,
        )
        child_ds = DataSource.objects.create(
            code="DS-REL-CHILD",
            name="users",
            data_source_type=db_type,
            visibility_level=pub_visibility,
            created_by=ds_owner,
        )
        DataSourceRelation.objects.create(
            from_datasource=child_ds,
            to_datasource=parent_ds,
            relation_type=DataSourceRelation.RelationType.DEPENDS_ON,
            created_by=ds_owner,
        )
        table_struct = DataSourceStructure.objects.create(
            datasource=parent_ds,
            kind=DataSourceStructure.Kind.TABLE,
            name="users",
        )

        resolved = resolve_structure_datasources(parent_ds, [table_struct], regular_user)
        assert resolved == {table_struct.id: child_ds}


@pytest.mark.django_db
class TestBuildDatasourceDiagram:
    def test_returns_none_when_no_structures_or_non_diagrammable(self, ds_owner, db_type):
        ds = DataSource.objects.create(
            code="DS-DIAG-NONE",
            name="Diag None",
            data_source_type=db_type,
            created_by=ds_owner,
        )
        assert build_datasource_diagram(ds, []) is None

        empty_schema = DataSourceStructure.objects.create(
            datasource=ds,
            kind=DataSourceStructure.Kind.SCHEMA,
            name="empty_schema",
        )
        sheet_struct = DataSourceStructure.objects.create(
            datasource=ds,
            kind=DataSourceStructure.Kind.SHEET,
            name="Hoja1",
        )
        roots = list(ds.structures.filter(parent__isnull=True).prefetch_related("children", "children__fields"))
        assert build_datasource_diagram(ds, roots) is None
        assert empty_schema.id != sheet_struct.id

    def test_builds_erd_mode_with_nodes_linked_code_and_fk_edges(self, ds_owner, db_type):
        ds = DataSource.objects.create(
            code="DS-DIAG-ERD",
            name="Diag ERD",
            data_source_type=db_type,
            created_by=ds_owner,
        )
        linked_users_ds = DataSource.objects.create(
            code="DS-LINKED-USERS",
            name="users",
            data_source_type=db_type,
            created_by=ds_owner,
        )
        schema = DataSourceStructure.objects.create(
            datasource=ds,
            kind=DataSourceStructure.Kind.SCHEMA,
            name="public",
        )
        users_tbl = DataSourceStructure.objects.create(
            datasource=ds,
            parent=schema,
            kind=DataSourceStructure.Kind.TABLE,
            name="users",
            display_name="Usuarios",
        )
        DataSourceField.objects.create(
            structure=users_tbl,
            name="id",
            data_type=DataSourceField.DataType.INTEGER,
            is_primary_key=True,
            is_nullable=False,
        )
        orders_tbl = DataSourceStructure.objects.create(
            datasource=ds,
            parent=schema,
            kind=DataSourceStructure.Kind.TABLE,
            name="orders",
            display_name="Órdenes",
        )
        DataSourceField.objects.create(
            structure=orders_tbl,
            name="id",
            data_type=DataSourceField.DataType.INTEGER,
            is_primary_key=True,
            is_nullable=False,
        )
        DataSourceField.objects.create(
            structure=orders_tbl,
            name="user_id",
            data_type=DataSourceField.DataType.INTEGER,
            is_foreign_key=True,
            is_nullable=False,
            metadata={"referenced_table": "public.users", "referenced_column": "id"},
        )

        roots = list(
            ds.structures.filter(parent__isnull=True).prefetch_related("children", "children__fields")
        )
        diagram = build_datasource_diagram(
            ds,
            roots,
            structure_ds_map={users_tbl.id: linked_users_ds},
        )

        assert diagram is not None
        assert diagram["mode"] == "erd"
        assert len(diagram["nodes"]) == 2
        assert all(n["type"] == "erdNode" for n in diagram["nodes"])

        nodes_by_name = {n["data"]["name"]: n for n in diagram["nodes"]}
        assert nodes_by_name["users"]["data"]["linked_code"] == "DS-LINKED-USERS"
        assert nodes_by_name["orders"]["data"]["linked_code"] is None

        assert len(diagram["edges"]) == 1
        edge = diagram["edges"][0]
        assert edge["source"] == f"struct-{orders_tbl.id}"
        assert edge["target"] == f"struct-{users_tbl.id}"
        assert edge["data"] == {"source_field": "user_id", "target_field": "id"}

    def test_builds_api_mode_for_endpoints(self, ds_owner, db_type):
        ds = DataSource.objects.create(
            code="DS-DIAG-API",
            name="Diag API",
            data_source_type=db_type,
            created_by=ds_owner,
        )
        endpoint = DataSourceStructure.objects.create(
            datasource=ds,
            kind=DataSourceStructure.Kind.ENDPOINT,
            name="/api/v1/customers",
            display_name="Listar Clientes",
        )
        DataSourceField.objects.create(
            structure=endpoint,
            name="email",
            data_type=DataSourceField.DataType.STRING,
        )

        roots = list(
            ds.structures.filter(parent__isnull=True).prefetch_related("children", "children__fields")
        )
        diagram = build_datasource_diagram(ds, roots)

        assert diagram is not None
        assert diagram["mode"] == "api"
        assert diagram["edges"] == []
        assert len(diagram["nodes"]) == 1
        node = diagram["nodes"][0]
        assert node["type"] == "apiNode"
        assert node["data"]["name"] == "/api/v1/customers"
        assert len(node["data"]["fields"]) == 1

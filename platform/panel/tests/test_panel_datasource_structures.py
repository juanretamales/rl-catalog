"""Isolated functional UI tests for Panel DataSource Structures & Fields views."""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from core.models import (
    DataSource,
    DataSourceField,
    DataSourceStructure,
    DataSourceType,
)

User = get_user_model()


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="struct_staff",
        email="struct_staff@rl.local",
        password="Password123!",
        is_staff=True,
        is_superuser=True,
        login_habilitado=True,
    )


@pytest.fixture
def owner_user(db):
    return User.objects.create_user(
        username="struct_owner",
        email="struct_owner@rl.local",
        password="Password123!",
        is_staff=False,
        is_superuser=False,
        login_habilitado=True,
    )


@pytest.fixture
def unauthorized_user(db):
    return User.objects.create_user(
        username="struct_other",
        email="struct_other@rl.local",
        password="Password123!",
        is_staff=False,
        is_superuser=False,
        login_habilitado=True,
    )


@pytest.fixture
def datasource_with_structures(db, owner_user):
    ds_type, _ = DataSourceType.objects.get_or_create(
        code="POSTGRES",
        defaults={"name": "PostgreSQL"},
    )
    ds = DataSource.objects.create(
        code="DS-PANEL-STRUCT",
        name="Panel Struct DS",
        data_source_type=ds_type,
        status=DataSource.Status.PUBLISHED,
        created_by=owner_user,
    )
    schema = DataSourceStructure.objects.create(
        datasource=ds,
        kind=DataSourceStructure.Kind.SCHEMA,
        name="public",
        display_name="public",
        source_description="DDL schema comment",
        created_by=owner_user,
    )
    table = DataSourceStructure.objects.create(
        datasource=ds,
        parent=schema,
        kind=DataSourceStructure.Kind.TABLE,
        name="customers",
        display_name="customers",
        source_description="DDL customers table",
        created_by=owner_user,
    )
    field = DataSourceField.objects.create(
        structure=table,
        name="email",
        display_name="email",
        data_type=DataSourceField.DataType.STRING,
        source_description="DDL email column",
        created_by=owner_user,
    )
    return ds, schema, table, field


@pytest.mark.django_db
class TestPanelDatasourceStructuresAuthorization:
    def test_anonymous_and_unauthorized_users_denied(
        self, client, unauthorized_user, datasource_with_structures
    ):
        ds, _, table, field = datasource_with_structures
        urls = [
            reverse("panel_datasource_structures", kwargs={"code": ds.code}),
            reverse(
                "panel_datasource_structure_edit",
                kwargs={"code": ds.code, "structure_id": table.id},
            ),
            reverse(
                "panel_datasource_field_edit",
                kwargs={"code": ds.code, "field_id": field.id},
            ),
        ]

        # Anonymous user is denied
        for url in urls:
            resp_anon = client.get(url)
            assert resp_anon.status_code in (302, 403)

        # Authenticated user without edit permission receives 403 acceso_denegado
        client.force_login(unauthorized_user)
        for url in urls:
            resp_unauth = client.get(url)
            assert resp_unauth.status_code == 403
            assert "portal/acceso_denegado.html" in [t.name for t in resp_unauth.templates]

        resp_post_struct = client.post(
            urls[1],
            {"display_name": "Hack", "description": "Hack"},
        )
        assert resp_post_struct.status_code == 403
        table.refresh_from_db()
        assert table.display_name == "customers"

        resp_post_field = client.post(
            urls[2],
            {"display_name": "Hack", "description": "Hack"},
        )
        assert resp_post_field.status_code == 403
        field.refresh_from_db()
        assert field.display_name == "email"

    def test_deleted_datasource_denied_even_for_staff(
        self, client, staff_user, datasource_with_structures
    ):
        ds, _, _, _ = datasource_with_structures
        ds.status = DataSource.Status.DELETED
        ds.save(update_fields=["status"])

        client.force_login(staff_user)
        resp = client.get(reverse("panel_datasource_structures", kwargs={"code": ds.code}))
        assert resp.status_code == 403
        assert "portal/acceso_denegado.html" in [t.name for t in resp.templates]

    def test_owner_and_staff_allowed_on_get(
        self, client, owner_user, staff_user, datasource_with_structures
    ):
        ds, schema, _, _ = datasource_with_structures
        url = reverse("panel_datasource_structures", kwargs={"code": ds.code})

        for user in (owner_user, staff_user):
            client.force_login(user)
            resp = client.get(url)
            assert resp.status_code == 200
            template_names = [t.name for t in resp.templates]
            assert "panel/catalog/datasource_structures.html" in template_names
            assert resp.context["ds"] == ds
            assert list(resp.context["root_structures"]) == [schema]


@pytest.mark.django_db
class TestPanelDatasourceStructuresEditViews:
    def test_nonexistent_resources_return_404(
        self, client, staff_user, datasource_with_structures
    ):
        ds, _, _, _ = datasource_with_structures
        client.force_login(staff_user)

        assert (
            client.get(
                reverse("panel_datasource_structures", kwargs={"code": "NO-SUCH-DS"})
            ).status_code
            == 404
        )
        assert (
            client.post(
                reverse(
                    "panel_datasource_structure_edit",
                    kwargs={"code": ds.code, "structure_id": 999999},
                ),
                {"display_name": "X", "description": "Y"},
            ).status_code
            == 404
        )
        assert (
            client.post(
                reverse(
                    "panel_datasource_field_edit",
                    kwargs={"code": ds.code, "field_id": 999999},
                ),
                {"display_name": "X", "description": "Y"},
            ).status_code
            == 404
        )

    def test_post_structure_edit_updates_display_name_and_description_preserves_source(
        self, client, owner_user, datasource_with_structures
    ):
        ds, _, table, _ = datasource_with_structures
        client.force_login(owner_user)

        edit_url = reverse(
            "panel_datasource_structure_edit",
            kwargs={"code": ds.code, "structure_id": table.id},
        )
        list_url = reverse("panel_datasource_structures", kwargs={"code": ds.code})

        resp = client.post(
            edit_url,
            {
                "display_name": "  Clientes Activos  ",
                "description": "  Tabla maestra de clientes.  ",
                "source_description": "IGNORED_OVERWRITE",
            },
        )
        assert resp.status_code == 302
        assert resp.url == list_url

        table.refresh_from_db()
        assert table.display_name == "Clientes Activos"
        assert table.description == "Tabla maestra de clientes."
        assert table.source_description == "DDL customers table"
        assert table.updated_by == owner_user

    def test_post_field_edit_updates_display_name_and_description_preserves_source(
        self, client, staff_user, datasource_with_structures
    ):
        ds, _, _, field = datasource_with_structures
        client.force_login(staff_user)

        edit_url = reverse(
            "panel_datasource_field_edit",
            kwargs={"code": ds.code, "field_id": field.id},
        )
        list_url = reverse("panel_datasource_structures", kwargs={"code": ds.code})

        resp = client.post(
            edit_url,
            {
                "display_name": "  Correo Electrónico  ",
                "description": "  Email principal de contacto.  ",
                "source_description": "IGNORED_OVERWRITE",
            },
        )
        assert resp.status_code == 302
        assert resp.url == list_url

        field.refresh_from_db()
        assert field.display_name == "Correo Electrónico"
        assert field.description == "Email principal de contacto."
        assert field.source_description == "DDL email column"
        assert field.updated_by == staff_user

    def test_pagination_filter_and_redirect_preserves_query_params(
        self, client, staff_user, datasource_with_structures
    ):
        ds, schema, _, _ = datasource_with_structures
        extra_tables = []
        for idx in range(12):
            extra_tables.append(
                DataSourceStructure.objects.create(
                    datasource=ds,
                    parent=schema,
                    kind=DataSourceStructure.Kind.TABLE,
                    name=f"extra_{idx:02d}",
                    display_name=f"extra_{idx:02d}",
                    sort_order=idx + 10,
                    created_by=staff_user,
                )
            )

        client.force_login(staff_user)
        list_url = reverse("panel_datasource_structures", kwargs={"code": ds.code})

        # Page 1 has 10 items, Page 2 has 3 items (1 original + 12 extra = 13)
        resp_p1 = client.get(list_url)
        assert resp_p1.status_code == 200
        assert len(resp_p1.context["page_obj"].object_list) == 10

        resp_p2 = client.get(f"{list_url}?page=2")
        assert resp_p2.status_code == 200
        assert len(resp_p2.context["page_obj"].object_list) == 3

        # Filter ?q=extra_11 narrows to 1 item
        resp_q = client.get(f"{list_url}?q=extra_11")
        assert resp_q.status_code == 200
        assert len(resp_q.context["page_obj"].object_list) == 1

        # POST structure edit preserves page and q on redirect
        edit_url = reverse(
            "panel_datasource_structure_edit",
            kwargs={"code": ds.code, "structure_id": extra_tables[11].id},
        )
        resp_post = client.post(
            edit_url,
            {
                "display_name": "Extra 11",
                "description": "Updated on page 2",
                "page": "2",
                "q": "extra",
            },
        )
        assert resp_post.status_code == 302
        assert resp_post.url == f"{list_url}?page=2&q=extra"

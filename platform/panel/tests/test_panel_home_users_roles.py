"""Isolated functional UI tests for Panel Home, Users CRUD, and Roles CRUD (Lote 2A)."""

import pytest
from django.urls import reverse
from core.models import User, GovernanceRole, ContributionRole, ArtifactRole


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="panel_admin",
        email="panel_admin@rl.local",
        password="Password123!",
        is_staff=True,
        is_superuser=True,
        login_habilitado=True,
    )


@pytest.fixture
def regular_user(db):
    return User.objects.create_user(
        username="regular_user",
        email="regular@rl.local",
        password="Password123!",
        is_staff=False,
        is_superuser=False,
        login_habilitado=True,
    )


@pytest.mark.django_db
class TestPanelHomeViews:
    def test_panel_home_blocks_anonymous_and_regular_users(self, client, regular_user):
        url = reverse("panel_home")
        resp_anon = client.get(url)
        assert resp_anon.status_code == 302

        client.force_login(regular_user)
        resp_reg = client.get(url)
        assert resp_reg.status_code == 302

    def test_panel_home_renders_for_staff(self, client, staff_user):
        client.force_login(staff_user)
        resp = client.get(reverse("panel_home"))
        assert resp.status_code == 200
        assert "panel/dashboard/home.html" in [t.name for t in resp.templates]
        assert 'id="panelMobileNav"' in resp.content.decode("utf-8")


@pytest.mark.django_db
class TestPanelUsersCRUD:
    def test_panel_users_blocks_anonymous_and_regular_users(self, client, regular_user):
        for url in (
            reverse("panel_users"),
            reverse("panel_user_create"),
            reverse("panel_user_edit", kwargs={"user_id": regular_user.id}),
            reverse("panel_user_delete", kwargs={"user_id": regular_user.id}),
        ):
            assert client.get(url).status_code == 302

        client.force_login(regular_user)
        for url in (
            reverse("panel_users"),
            reverse("panel_user_create"),
            reverse("panel_user_edit", kwargs={"user_id": regular_user.id}),
            reverse("panel_user_delete", kwargs={"user_id": regular_user.id}),
        ):
            assert client.get(url).status_code == 302

    def test_panel_users_list_and_filters(self, client, staff_user, regular_user):
        client.force_login(staff_user)
        resp = client.get(reverse("panel_users"), {"search": "regular", "is_active": "true"})
        assert resp.status_code == 200
        assert "panel/organization/users.html" in [t.name for t in resp.templates]
        usernames = [u.username for u in resp.context["users"]]
        assert "regular_user" in usernames
        assert "panel_admin" not in usernames

    def test_panel_user_create_validation_and_success(self, client, staff_user):
        client.force_login(staff_user)
        url = reverse("panel_user_create")

        # GET form
        assert client.get(url).status_code == 200

        # Invalid POST: missing username and bad JSON
        resp_bad = client.post(url, {"username": "", "metadata": "{bad json"})
        assert resp_bad.status_code == 200
        assert not User.objects.filter(username="").exists()

        # Invalid POST: login enabled without password
        resp_nopass = client.post(url, {"username": "nopass_u", "login_habilitado": "on"})
        assert resp_nopass.status_code == 200
        assert not User.objects.filter(username="nopass_u").exists()

        # Valid POST
        resp_ok = client.post(
            url,
            {
                "username": "nuevo_operador",
                "first_name": "Ana",
                "email": "ana@rl.local",
                "is_active": "on",
                "login_habilitado": "on",
                "password": "StrongPassword123!",
                "metadata": '{"area": "datos"}',
            },
        )
        assert resp_ok.status_code == 302
        created = User.objects.get(username="nuevo_operador")
        assert created.email == "ana@rl.local"
        assert created.check_password("StrongPassword123!")
        assert created.metadata == {"area": "datos"}

    def test_panel_user_edit_delete_and_404(self, client, staff_user, regular_user):
        client.force_login(staff_user)

        edit_url = reverse("panel_user_edit", kwargs={"user_id": regular_user.id})
        assert client.get(edit_url).status_code == 200

        resp_edit = client.post(
            edit_url,
            {
                "username": "regular_updated",
                "first_name": "Carlos",
                "email": "carlos@rl.local",
                "is_active": "on",
            },
        )
        assert resp_edit.status_code == 302
        regular_user.refresh_from_db()
        assert regular_user.username == "regular_updated"

        del_url = reverse("panel_user_delete", kwargs={"user_id": regular_user.id})
        assert client.get(del_url).status_code == 200
        assert client.post(del_url).status_code == 302
        assert not User.objects.filter(id=regular_user.id).exists()

        assert client.get(reverse("panel_user_edit", kwargs={"user_id": 999999})).status_code == 404


@pytest.mark.django_db
class TestPanelRolesCRUD:
    def test_contribution_and_artifact_roles_require_staff(self, client, regular_user):
        for name in ("panel_contributionroles", "panel_artifactroles", "panel_governanceroles"):
            assert client.get(reverse(name)).status_code == 302

        client.force_login(regular_user)
        for name in ("panel_contributionroles", "panel_artifactroles", "panel_governanceroles"):
            assert client.get(reverse(name)).status_code == 302

    def test_contribution_role_list_create_edit(self, client, staff_user):
        client.force_login(staff_user)
        assert client.get(reverse("panel_contributionroles")).status_code == 200
        assert client.get(reverse("panel_contributionrole_create")).status_code == 200

        resp_create = client.post(
            reverse("panel_contributionrole_create"),
            {"code": "REVIEWER", "name": "Revisor Técnico", "description": "Revisa PRs"},
        )
        assert resp_create.status_code == 302
        role = ContributionRole.objects.get(code="REVIEWER")

        edit_url = reverse("panel_contributionrole_edit", kwargs={"role_id": role.id})
        assert client.get(edit_url).status_code == 200
        resp_edit = client.post(
            edit_url,
            {"code": "REVIEWER", "name": "Revisor Senior", "description": "Actualizado"},
        )
        assert resp_edit.status_code == 302
        role.refresh_from_db()
        assert role.name == "Revisor Senior"

    def test_artifact_role_list_create_edit_and_404(self, client, staff_user):
        client.force_login(staff_user)
        assert client.get(reverse("panel_artifactroles")).status_code == 200
        assert client.get(reverse("panel_artifactrole_create")).status_code == 200

        resp_create = client.post(
            reverse("panel_artifactrole_create"),
            {"name": "Operador ETL", "description": "Monitorea pipelines"},
        )
        assert resp_create.status_code == 302
        role = ArtifactRole.objects.get(name="Operador ETL")

        edit_url = reverse("panel_artifactrole_edit", kwargs={"role_id": role.id})
        assert client.get(edit_url).status_code == 200
        resp_edit = client.post(
            edit_url,
            {"name": "Operador ETL Senior", "description": "Actualizado"},
        )
        assert resp_edit.status_code == 302
        role.refresh_from_db()
        assert role.name == "Operador ETL Senior"

        assert client.get(reverse("panel_artifactrole_edit", kwargs={"role_id": 999999})).status_code == 404

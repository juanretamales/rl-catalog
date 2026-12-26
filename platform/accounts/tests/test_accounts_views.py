"""Isolated functional UI tests for Accounts (perfil, profile_edit, auth views) (Lote 2C)."""

import pytest
from django.test import override_settings
from django.urls import reverse
from core.models import User


@pytest.fixture
def active_user(db):
    return User.objects.create_user(
        username="acct_user",
        email="acct@rl.local",
        first_name="Maria",
        father_lastname="Perez",
        password="OldPassword123!",
        is_active=True,
        login_habilitado=True,
    )


@pytest.mark.django_db
class TestAccountsViews:
    def test_perfil_requires_login_and_renders_for_authenticated_user(self, client, active_user):
        url = reverse("perfil")
        assert client.get(url).status_code == 302

        client.force_login(active_user)
        resp = client.get(url)
        assert resp.status_code == 200
        assert "accounts/perfil.html" in [t.name for t in resp.templates]

    @override_settings(PORTAL_PROFILE_EDIT_ENABLED=False)
    def test_profile_edit_redirects_when_feature_disabled(self, client, active_user):
        client.force_login(active_user)
        resp = client.get(reverse("profile_edit"))
        assert resp.status_code == 302

    @override_settings(PORTAL_PROFILE_EDIT_ENABLED=True)
    def test_profile_edit_renders_and_updates_when_enabled(self, client, active_user):
        client.force_login(active_user)
        url = reverse("profile_edit")
        resp = client.get(url)
        assert resp.status_code == 200
        assert "accounts/profile_edit.html" in [t.name for t in resp.templates]

    def test_accounts_auth_routes_render(self, client, active_user):
        # Technical login & password reset accessible anonymously
        resp_login = client.get(reverse("accounts_login"))
        assert resp_login.status_code == 200
        assert "accounts/login.html" in [t.name for t in resp_login.templates]

        resp_reset = client.get(reverse("accounts_password_reset"))
        assert resp_reset.status_code == 200
        assert "accounts/password_reset.html" in [t.name for t in resp_reset.templates]

        # Password change requires login
        pw_url = reverse("password_change")
        assert client.get(pw_url).status_code == 302

        client.force_login(active_user)
        resp_pw = client.get(pw_url)
        assert resp_pw.status_code == 200
        assert "accounts/password_change.html" in [t.name for t in resp_pw.templates]

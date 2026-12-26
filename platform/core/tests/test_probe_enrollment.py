"""
Tests de integración y dominio para Fase A:
Enrollment automático con Ed25519 y rotación de llaves de RL Probe.
"""

from datetime import timedelta
import hashlib
import json
import time
import uuid

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from django.contrib.auth import get_user_model
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
import pytest

from core.models import RLProbeNode, ProbeEnrollmentToken
from core.services.probe_enrollment import (
    ENROLLMENT_TOKEN_PREFIX,
    build_canonical_string,
    generate_enrollment_token,
    hash_enrollment_token,
)

User = get_user_model()


def _new_ed25519_keypair() -> tuple[Ed25519PrivateKey, str]:
    priv = Ed25519PrivateKey.generate()
    pub_hex = priv.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    ).hex()
    return priv, pub_hex


def _sign_probe_headers(
    priv: Ed25519PrivateKey,
    probe_id: str,
    method: str,
    path: str,
    body_bytes: bytes = b"",
    timestamp: int | None = None,
    nonce: str | None = None,
) -> dict[str, str]:
    ts = int(time.time()) if timestamp is None else timestamp
    nonce_val = nonce or str(uuid.uuid4())
    canonical = build_canonical_string(method, path, ts, nonce_val, body_bytes)
    sig_hex = priv.sign(canonical.encode("utf-8")).hex()
    return {
        "HTTP_X_RL_PROBE_ID": probe_id,
        "HTTP_X_RL_TIMESTAMP": str(ts),
        "HTTP_X_RL_NONCE": nonce_val,
        "HTTP_X_RL_SIGNATURE": f"ed25519={sig_hex}",
    }


@pytest.mark.django_db
class TestProbeEnrollmentLifecycle:
    def test_generate_token_stores_only_sha256_hash(self):
        user = User.objects.create_user(username="admin_tok", password="x", is_staff=True)
        token_obj, raw_token = generate_enrollment_token(created_by=user, label="Finanzas")

        assert raw_token.startswith(ENROLLMENT_TOKEN_PREFIX)
        assert len(raw_token) == len(ENROLLMENT_TOKEN_PREFIX) + 64
        assert token_obj.token_hash == hash_enrollment_token(raw_token)
        assert token_obj.token_hash != raw_token
        assert token_obj.label == "Finanzas"
        assert token_obj.is_valid

    def test_enroll_success_creates_ed25519_node_and_consumes_token(self, client):
        user = User.objects.create_user(username="admin_enr", password="x", is_staff=True)
        token_obj, raw_token = generate_enrollment_token(created_by=user, label="Prod")
        _, probe_pub_hex = _new_ed25519_keypair()

        url = reverse("probe-enroll")
        payload = {
            "probe_id": "probe-finanzas-01",
            "base_url": "https://probe-fin.internal:8080",
            "probe_public_key": probe_pub_hex,
            "probe_version": "1.2.0",
        }
        resp = client.post(
            url,
            data=json.dumps(payload),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {raw_token}",
        )

        assert resp.status_code == 200
        body = resp.json()
        assert body["probe_id"] == "probe-finanzas-01"
        assert body["probe_code"] == "probe-finanzas-01"
        assert body["auth_mode"] == RLProbeNode.AuthMode.ED25519
        assert body["key_status"] == RLProbeNode.KeyStatus.ACTIVE
        assert body["key_id"].startswith("rl-ed25519-")
        assert len(body["rl_public_key"]) == 64
        assert body["expires_at"]

        node = RLProbeNode.objects.get(probe_id="probe-finanzas-01")
        assert node.probe_public_key == probe_pub_hex
        assert node.probe_version == "1.2.0"
        assert node.created_by == user

        token_obj.refresh_from_db()
        assert token_obj.used_at is not None
        assert token_obj.enrolled_node == node

        # Reusing the same token must fail with 401
        resp_reuse = client.post(
            url,
            data=json.dumps(payload),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {raw_token}",
        )
        assert resp_reuse.status_code == 401
        assert resp_reuse.json()["code"] == "token_used"

    def test_enroll_rejects_expired_and_revoked_and_missing_tokens(self, client):
        _, probe_pub_hex = _new_ed25519_keypair()
        url = reverse("probe-enroll")
        payload = {
            "probe_id": "probe-sec-01",
            "probe_public_key": probe_pub_hex,
        }

        # Missing Authorization header
        resp_missing = client.post(url, data=json.dumps(payload), content_type="application/json")
        assert resp_missing.status_code == 401

        # Expired token
        tok_exp, raw_exp = generate_enrollment_token()
        tok_exp.expires_at = timezone.now() - timedelta(minutes=1)
        tok_exp.save(update_fields=["expires_at"])
        resp_exp = client.post(
            url,
            data=json.dumps(payload),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {raw_exp}",
        )
        assert resp_exp.status_code == 401
        assert resp_exp.json()["code"] == "token_expired"

        # Revoked token
        tok_rev, raw_rev = generate_enrollment_token()
        tok_rev.revoked_at = timezone.now()
        tok_rev.save(update_fields=["revoked_at"])
        resp_rev = client.post(
            url,
            data=json.dumps(payload),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {raw_rev}",
        )
        assert resp_rev.status_code == 401
        assert resp_rev.json()["code"] == "token_revoked"

    @override_settings(
        RL_PLATFORM_ED25519_PRIVATE_KEY="01" * 32
    )
    def test_rotate_key_and_keyring_with_active_grace_revoked_expired(self, client):
        priv_old, pub_old = _new_ed25519_keypair()
        priv_new, pub_new = _new_ed25519_keypair()

        node = RLProbeNode.objects.create(
            code="probe-rot-01",
            name="Probe Rotación",
            base_url="https://probe-rot.local:8080",
            probe_id="probe-rot-01",
            key_id="rl-ed25519-init",
            status=RLProbeNode.Status.ACTIVE,
            auth_mode=RLProbeNode.AuthMode.ED25519,
            probe_public_key=pub_old,
            key_status=RLProbeNode.KeyStatus.ACTIVE,
            key_expires_at=timezone.now() + timedelta(days=30),
        )

        keyring_url = reverse("probe-keyring")
        rotate_url = reverse("probe-rotate-key")

        # 1. GET keyring with ACTIVE key
        headers_get = _sign_probe_headers(priv_old, node.probe_id, "GET", keyring_url)
        resp_kr = client.get(keyring_url, **headers_get)
        assert resp_kr.status_code == 200
        kr_data = resp_kr.json()
        assert len(kr_data["keys"]) == 1
        assert kr_data["keys"][0]["status"] == "ACTIVE"

        # 2. POST rotate-key while in GRACE status
        node.key_status = RLProbeNode.KeyStatus.GRACE
        node.save(update_fields=["key_status"])

        rotate_body = json.dumps({
            "new_probe_public_key": pub_new,
            "probe_version": "1.3.0",
        }).encode("utf-8")
        headers_rot = _sign_probe_headers(
            priv_old, node.probe_id, "POST", rotate_url, body_bytes=rotate_body
        )
        resp_rot = client.post(
            rotate_url,
            data=rotate_body,
            content_type="application/json",
            **headers_rot,
        )
        assert resp_rot.status_code == 200
        rot_data = resp_rot.json()
        assert rot_data["key_status"] == RLProbeNode.KeyStatus.ACTIVE

        node.refresh_from_db()
        assert node.probe_public_key == pub_new
        assert node.probe_version == "1.3.0"

        # 3. Old key must now be rejected, new key accepted
        headers_old_after = _sign_probe_headers(priv_old, node.probe_id, "GET", keyring_url)
        assert client.get(keyring_url, **headers_old_after).status_code == 401

        headers_new_after = _sign_probe_headers(priv_new, node.probe_id, "GET", keyring_url)
        assert client.get(keyring_url, **headers_new_after).status_code == 200

        # 4. REVOKED and EXPIRED keys must be rejected (403)
        for bad_status in (
            RLProbeNode.KeyStatus.REVOKED,
            RLProbeNode.KeyStatus.EXPIRED,
        ):
            node.key_status = bad_status
            node.save(update_fields=["key_status"])
            headers_bad = _sign_probe_headers(priv_new, node.probe_id, "GET", keyring_url)
            resp_bad = client.get(keyring_url, **headers_bad)
            assert resp_bad.status_code == 403
            assert resp_bad.json()["code"] == "key_status_rejected"


@pytest.mark.django_db
class TestPanelProbeEnrollmentTokenView:
    def test_non_admin_cannot_generate_enrollment_token(self, client):
        user = User.objects.create_user(username="reader", password="x", is_staff=False)
        client.force_login(user)
        resp = client.post(reverse("panel_probenode_enrollment_token"), {"label": "Test"})
        assert resp.status_code == 302

    def test_admin_generates_enrollment_token_html_and_json(self, client):
        admin = User.objects.create_user(
            username="panel_admin", password="x", is_staff=True, is_superuser=True
        )
        client.force_login(admin)

        url = reverse("panel_probenode_enrollment_token")

        # HTML form POST
        resp_html = client.post(url, {"label": "Probe Bodega"})
        assert resp_html.status_code == 200
        html_text = resp_html.content.decode("utf-8")
        assert "rl-probe enroll" in html_text
        assert ENROLLMENT_TOKEN_PREFIX in html_text
        assert ProbeEnrollmentToken.objects.filter(label="Probe Bodega").exists()

        # JSON POST
        resp_json = client.post(
            url,
            data=json.dumps({"label": "Probe Analytics"}),
            content_type="application/json",
        )
        assert resp_json.status_code == 200
        data = resp_json.json()
        assert data["status"] == "success"
        assert data["token"].startswith(ENROLLMENT_TOKEN_PREFIX)
        assert "rl-probe enroll" in data["cli_command"]
        assert ProbeEnrollmentToken.objects.filter(
            token_hash=hashlib.sha256(data["token"].encode("utf-8")).hexdigest()
        ).exists()

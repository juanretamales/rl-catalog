"""Tests de integración API para POST /api/probes/schema-sync/."""

import json
import time
import uuid

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from django.contrib.auth import get_user_model
from django.urls import reverse
import pytest
from rest_framework.test import APIClient

from core.models import (
    DataSource,
    DataSourceStructure,
    DataSourceStructureSnapshot,
    DataSourceType,
    RLProbeNode,
)
from core.services.probe_enrollment import build_canonical_string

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
    body_bytes: bytes,
) -> dict[str, str]:
    ts = int(time.time())
    nonce = str(uuid.uuid4())
    canonical = build_canonical_string(method, path, ts, nonce, body_bytes)
    sig_hex = priv.sign(canonical.encode("utf-8")).hex()
    return {
        "HTTP_X_RL_PROBE_ID": probe_id,
        "HTTP_X_RL_TIMESTAMP": str(ts),
        "HTTP_X_RL_NONCE": nonce,
        "HTTP_X_RL_SIGNATURE": f"ed25519={sig_hex}",
    }


@pytest.fixture
def sync_context(db):
    owner = User.objects.create_user(username="sync_owner", password="Password123!")
    ds_type, _ = DataSourceType.objects.get_or_create(
        code="POSTGRES",
        defaults={"name": "PostgreSQL"},
    )
    ds = DataSource.objects.create(
        code="DS-API-SYNC",
        name="API Sync DS",
        data_source_type=ds_type,
        created_by=owner,
    )
    structure = DataSourceStructure.objects.create(
        datasource=ds,
        kind=DataSourceStructure.Kind.TABLE,
        name="invoices",
        display_name="invoices",
    )
    priv, pub_hex = _new_ed25519_keypair()
    probe = RLProbeNode.objects.create(
        code="probe-sync-ed",
        name="Probe Sync Ed25519",
        base_url="https://probe-sync.local",
        probe_id="probe-sync-ed",
        status=RLProbeNode.Status.ACTIVE,
        auth_mode=RLProbeNode.AuthMode.ED25519,
        probe_public_key=pub_hex,
        key_status=RLProbeNode.KeyStatus.ACTIVE,
    )
    return ds, structure, probe, priv


@pytest.mark.django_db
class TestProbeSchemaSyncAPI:
    def test_unauthenticated_request_returns_401(self, client, sync_context):
        _, structure, _, _ = sync_context
        url = reverse("probe-schema-sync")
        resp = client.post(
            url,
            data=json.dumps({"structure_id": structure.id, "fields": []}),
            content_type="application/json",
        )
        assert resp.status_code == 401

    def test_non_staff_user_returns_403(self, sync_context):
        _, structure, _, _ = sync_context
        regular = User.objects.create_user(username="regular_sync", password="Password123!")
        api_client = APIClient()
        api_client.force_authenticate(user=regular)

        url = reverse("probe-schema-sync")
        resp = api_client.post(
            url,
            data={"structure_id": structure.id, "fields": []},
            format="json",
        )
        assert resp.status_code == 403

    def test_ed25519_signed_sync_returns_200_and_creates_snapshot(self, client, sync_context):
        _, structure, probe, priv = sync_context
        url = reverse("probe-schema-sync")

        payload_1 = {
            "structure_id": structure.id,
            "row_count": 1000,
            "size_bytes": 50000,
            "fields": [
                {
                    "name": "id",
                    "type": "BIGINT",
                    "nullable": False,
                    "is_pk": True,
                    "description": "PK factura",
                },
                {
                    "name": "total",
                    "type": "NUMERIC(10,2)",
                    "nullable": False,
                },
            ],
        }
        body_1 = json.dumps(payload_1).encode("utf-8")
        headers_1 = _sign_probe_headers(priv, probe.probe_id, "POST", url, body_1)
        resp_1 = client.post(url, data=body_1, content_type="application/json", **headers_1)

        assert resp_1.status_code == 200
        data_1 = resp_1.json()
        assert data_1["version"] == "v1.0.0"
        assert data_1["added"] == 2
        assert data_1["missing"] == 0

        snapshot = DataSourceStructureSnapshot.objects.get(pk=data_1["snapshot_id"])
        assert snapshot.probe_node == probe
        assert snapshot.row_count == 1000

        # Segunda sincronización con +1 columna y +50,000 filas
        payload_2 = {
            "structure_id": structure.id,
            "row_count": 51000,
            "size_bytes": 150000,
            "fields": [
                {"name": "id", "type": "BIGINT", "nullable": False, "is_pk": True},
                {"name": "total", "type": "NUMERIC(10,2)", "nullable": False},
                {"name": "currency", "type": "VARCHAR(3)", "nullable": False},
            ],
        }
        body_2 = json.dumps(payload_2).encode("utf-8")
        headers_2 = _sign_probe_headers(priv, probe.probe_id, "POST", url, body_2)
        resp_2 = client.post(url, data=body_2, content_type="application/json", **headers_2)

        assert resp_2.status_code == 200
        data_2 = resp_2.json()
        assert data_2["version"] == "v1.1.0"
        assert data_2["added"] == 1
        assert data_2["delta_rows"] == 50000

    def test_invalid_ed25519_signature_returns_401(self, client, sync_context):
        _, structure, probe, _ = sync_context
        other_priv, _ = _new_ed25519_keypair()
        url = reverse("probe-schema-sync")
        body = json.dumps({"structure_id": structure.id, "fields": []}).encode("utf-8")
        headers = _sign_probe_headers(other_priv, probe.probe_id, "POST", url, body)

        resp = client.post(url, data=body, content_type="application/json", **headers)
        assert resp.status_code == 401

    def test_revoked_probe_key_returns_403(self, client, sync_context):
        _, structure, probe, priv = sync_context
        probe.key_status = RLProbeNode.KeyStatus.REVOKED
        probe.save(update_fields=["key_status"])

        url = reverse("probe-schema-sync")
        body = json.dumps({"structure_id": structure.id, "fields": []}).encode("utf-8")
        headers = _sign_probe_headers(priv, probe.probe_id, "POST", url, body)

        resp = client.post(url, data=body, content_type="application/json", **headers)
        assert resp.status_code == 403

    def test_staff_user_sync_by_datasource_code_and_batch(self, sync_context):
        ds, _, _, _ = sync_context
        staff = User.objects.create_user(
            username="staff_sync",
            password="Password123!",
            is_staff=True,
        )
        api_client = APIClient()
        api_client.force_authenticate(user=staff)

        url = reverse("probe-schema-sync")
        payload = {
            "structures": [
                {
                    "datasource_code": ds.code,
                    "structure_name": "payments",
                    "row_count": 250,
                    "fields": [
                        {"name": "payment_id", "type": "INTEGER", "is_pk": True, "nullable": False}
                    ],
                }
            ]
        }
        resp = api_client.post(url, data=payload, format="json")
        assert resp.status_code == 200
        body = resp.json()
        assert body["synced_count"] == 1
        assert body["results"][0]["version"] == "v1.0.0"
        assert DataSourceStructure.objects.filter(datasource=ds, name="payments").exists()

    def test_not_found_structure_returns_404(self, sync_context):
        staff = User.objects.create_user(
            username="staff_404",
            password="Password123!",
            is_staff=True,
        )
        api_client = APIClient()
        api_client.force_authenticate(user=staff)

        url = reverse("probe-schema-sync")
        resp = api_client.post(
            url,
            data={"structure_id": 999999, "fields": []},
            format="json",
        )
        assert resp.status_code == 404

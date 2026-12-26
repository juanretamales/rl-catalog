import json
import hashlib
import hmac
import time
from unittest import mock
from django.test import TestCase
from django.conf import settings
from core.models.rlProbeNode import RLProbeNode
from core.utils.probe_client import (
    ProbeClient,
    ProbeClientError,
    extract_probe_users,
    validate_probe_date,
    validate_probe_target,
)
import requests

class ProbeClientTest(TestCase):
    def setUp(self):
        self.node = RLProbeNode.objects.create(
            code="test-probe",
            name="Test Probe",
            base_url="http://localhost:8080",
            probe_id="test-probe-01",
            key_id="test-key",
            status=RLProbeNode.Status.ACTIVE
        )
        # Mocking the settings
        self.secret = "super-secret-key-123"
        settings.RL_PROBE_SECRETS = {
            "test-probe-01": self.secret
        }

    def test_client_init_success(self):
        client = ProbeClient("test-probe")
        self.assertEqual(client.node, self.node)
        self.assertEqual(client.secret, self.secret)

    def test_client_init_not_found(self):
        with self.assertRaises(ProbeClientError):
            ProbeClient("non-existent-probe")

    def test_sign_request(self):
        client = ProbeClient("test-probe")
        method = "POST"
        path = "/v1/query"
        body_bytes = b'{"target": "db1"}'
        
        with mock.patch('time.time', return_value=1234567890), mock.patch('uuid.uuid4', return_value="test-nonce"):
            headers = client.sign_request(method, path, body_bytes)
            
            self.assertEqual(headers["X-RL-Probe-ID"], "test-probe-01")
            self.assertEqual(headers["X-RL-Key-ID"], "test-key")
            self.assertEqual(headers["X-RL-Timestamp"], "1234567890")
            self.assertEqual(headers["X-RL-Nonce"], "test-nonce")
            
            body_hash = hashlib.sha256(body_bytes).hexdigest()
            canonical_str = f"POST/v1/query1234567890test-nonce{body_hash}"
            expected_sig = hmac.new(
                self.secret.encode('utf-8'),
                canonical_str.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()
            
            self.assertEqual(headers["X-RL-Signature"], f"sha256={expected_sig}")

    @mock.patch('requests.post')
    def test_query_success(self, mock_post):
        mock_response = mock.Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "ok", "data": []}
        mock_post.return_value = mock_response

        client = ProbeClient("test-probe")
        result = client.query(target="postgres-01", resources=["structures"])
        
        self.assertEqual(result["status"], "ok")
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        self.assertEqual(args[0], "http://localhost:8080/v1/query")
        self.assertIn("X-RL-Signature", kwargs["headers"])
        
        req_body = json.loads(kwargs["data"].decode('utf-8'))
        self.assertEqual(req_body["target"], "postgres-01")
        self.assertEqual(req_body["resources"], ["structures"])

    @mock.patch('requests.post')
    def test_query_http_error(self, mock_post):
        mock_response = mock.Mock()
        mock_response.status_code = 403
        mock_response.content = b'{"error": "Unauthorized"}'
        mock_response.json.return_value = {"error": "Unauthorized"}
        mock_response.text = '{"error": "Unauthorized"}'
        
        # requests.exceptions.HTTPError is raised by raise_for_status
        http_error = requests.exceptions.HTTPError("403 Client Error")
        http_error.response = mock_response
        mock_response.raise_for_status.side_effect = http_error
        
        mock_post.return_value = mock_response

        client = ProbeClient("test-probe")
        
        with self.assertRaises(ProbeClientError) as ctx:
            client.query(target="postgres-01", resources=["structures"])
            
        self.assertIn("HTTP Error 403", str(ctx.exception))
        self.assertIn("Unauthorized", str(ctx.exception))

    def test_validate_target_and_date_block_path_traversal(self):
        self.assertEqual(validate_probe_target("postgres-prod_01.main"), "postgres-prod_01.main")
        for bad_target in ("", "../etc/passwd", "db/prod", "db?date=1", "db#frag", "a..b"):
            with self.assertRaises(ProbeClientError):
                validate_probe_target(bad_target)

        self.assertIsNone(validate_probe_date(None))
        self.assertEqual(validate_probe_date("20261208"), "20261208")
        for bad_date in ("../../20260101", "2026-12-08", "20261301", "20260230", "abc"):
            with self.assertRaises(ProbeClientError):
                validate_probe_date(bad_date)

    @mock.patch('requests.get')
    def test_get_metrics_validates_params_before_network_call(self, mock_get):
        client = ProbeClient("test-probe")
        with self.assertRaises(ProbeClientError):
            client.get_metrics(target="pg-prod", date="../../etc/passwd")
        with self.assertRaises(ProbeClientError):
            client.get_metrics(target="../secret", date="20261208")
        mock_get.assert_not_called()

        mock_resp = mock.Mock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"target": "pg-prod", "records": []}
        mock_get.return_value = mock_resp
        data = client.get_metrics(target="pg-prod", date="20261208")
        self.assertEqual(data["target"], "pg-prod")
        self.assertEqual(mock_get.call_args[0][0], "http://localhost:8080/v1/targets/pg-prod/metrics?date=20261208")

    @mock.patch('requests.post')
    def test_query_users_routes_to_v1_users_endpoint(self, mock_post):
        mock_resp = mock.Mock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"target": "pg-prod", "users": [{"username": "alice"}]}
        mock_post.return_value = mock_resp

        client = ProbeClient("test-probe")
        resp = client.query(target="pg-prod", resources=["users"])
        self.assertEqual(mock_post.call_args[0][0], "http://localhost:8080/v1/users")
        self.assertEqual(extract_probe_users(resp), [{"username": "alice"}])

    def test_extract_probe_users_handles_all_contract_shapes(self):
        self.assertEqual(extract_probe_users({"users": [{"username": "u1"}]}), [{"username": "u1"}])
        self.assertEqual(extract_probe_users({"data": {"users": [{"username": "u2"}]}}), [{"username": "u2"}])
        self.assertEqual(extract_probe_users({"results": {"users": [{"username": "u3"}]}}), [{"username": "u3"}])
        self.assertEqual(extract_probe_users({}), [])
